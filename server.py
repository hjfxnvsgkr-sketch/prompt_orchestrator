#!/usr/bin/env python3
"""Prompt Orchestrator service.

Run with:

    uvicorn tools.prompt_orchestrator.server:app --host 0.0.0.0 --port 8060 --reload
"""

from __future__ import annotations

import asyncio
import json
import os
import secrets
import time
from dataclasses import dataclass, asdict
from enum import Enum
from importlib import metadata
from pathlib import Path
from typing import Dict, List, Optional

from fastapi import Body, Depends, FastAPI, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import requests

try:
    from tools.prompt_orchestrator.classifier import SUPPORTED_MODALITIES, classify_prompt, route_for_modality
except ImportError:
    # Allows running server.py directly without python -m / uvicorn module path.
    from classifier import SUPPORTED_MODALITIES, classify_prompt, route_for_modality

try:
    from prompt_orchestrator.entitlements import read_plan_from_env, has_capability_animation, has_capability_video
except Exception:
    from entitlements import read_plan_from_env, has_capability_animation, has_capability_video

SUPPORTED_ROUTES = tuple(sorted({route_for_modality(mod) for mod in SUPPORTED_MODALITIES}))

APP_ROOT = Path(__file__).resolve().parent
# Persist queue state in a user-writable location to avoid read-only app bundle issues.
DEFAULT_DATA_FILE = Path.home() / "Downloads" / "PromptOrchestrator" / "queue_state.json"
DATA_FILE = Path(os.environ.get("PO_QUEUE_PATH", DEFAULT_DATA_FILE))
DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
DEFAULT_TELEMETRY_LOG = Path.home() / "Downloads" / "PromptOrchestrator" / "telemetry.log"
TELEMETRY_LOG = Path(os.environ.get("PO_TELEMETRY_LOG", DEFAULT_TELEMETRY_LOG))
TELEMETRY_ENABLED = os.environ.get("PO_TELEMETRY_ENABLED", "0") == "1"

def _app_version() -> Optional[str]:
    env_version = os.getenv("PROMPT_ORCHESTRATOR_VERSION")
    if env_version:
        return env_version
    try:
        return metadata.version("prompt_orchestrator")
    except metadata.PackageNotFoundError:
        return None


def _normalize_test_headers(api_key: str, headers: Optional[Dict[str, str]]) -> Dict[str, str]:
    merged: Dict[str, str] = {}
    if api_key:
        merged["Authorization"] = f"Bearer {api_key}"
    if headers:
        for key, value in headers.items():
            if key and value:
                merged[str(key)] = str(value)
    return merged


def _probe_endpoint(endpoint: str, headers: Dict[str, str]) -> tuple[Optional[requests.Response], Optional[Exception]]:
    for method in ("OPTIONS", "HEAD"):
        try:
            response = requests.request(method, endpoint, headers=headers, timeout=5)
        except requests.RequestException as exc:
            return None, exc
        if response.status_code == 405:
            continue
        return response, None
    return response, None


def _map_probe_response(response: Optional[requests.Response], error: Optional[Exception]) -> str:
    if error is not None or response is None:
        return "endpoint_unreachable"
    status = response.status_code
    if 200 <= status < 300:
        return "ok"
    if status in (401, 403):
        return "invalid_key"
    if status == 402:
        return "insufficient_credit"
    if status == 429:
        return "rate_limited"
    if status in (404, 405, 415):
        return "endpoint_unreachable"
    return "unknown_error"


def now_ts() -> float:
    return time.time()


class JobStatus(str, Enum):
    queued = "queued"
    in_progress = "in_progress"
    completed = "completed"
    failed = "failed"


@dataclass
class Job:
    id: str
    prompt: str
    modality: str
    route: str
    payload: Dict[str, object]
    status: JobStatus
    submitter: str
    assignee: Optional[str]
    target_dir: Optional[str]
    result_path: Optional[str]
    error: Optional[str]
    created_at: float
    updated_at: float

    def to_dict(self) -> Dict[str, object]:
        data = asdict(self)
        data["status"] = self.status.value
        return data

    @classmethod
    def from_dict(cls, payload: Dict[str, object]) -> "Job":
        return cls(
            id=payload["id"],
            prompt=payload["prompt"],
            modality=payload["modality"],
            route=payload.get("route") or route_for_modality(payload["modality"]),
            payload=payload.get("payload", {}),
            status=JobStatus(payload["status"]),
            submitter=payload.get("submitter", "unknown"),
            assignee=payload.get("assignee"),
            target_dir=payload.get("target_dir"),
            result_path=payload.get("result_path"),
            error=payload.get("error"),
            created_at=payload.get("created_at", now_ts()),
            updated_at=payload.get("updated_at", now_ts()),
        )


class JobStore:
    def __init__(self, path: Path) -> None:
        self._path = path
        self._lock = asyncio.Lock()
        self._jobs: Dict[str, Job] = {}
        self._order: List[str] = []
        self._load()

    def _load(self) -> None:
        if not self._path.exists():
            return
        try:
            payload = json.loads(self._path.read_text(encoding="utf-8"))
            jobs = payload.get("jobs", [])
            order = payload.get("order", [])
            self._jobs = {item["id"]: Job.from_dict(item) for item in jobs}
            self._order = [job_id for job_id in order if job_id in self._jobs]
            # Fill missing order entries
            for job_id in self._jobs:
                if job_id not in self._order:
                    self._order.append(job_id)
        except Exception:
            backup = self._path.with_suffix(".corrupt")
            self._path.rename(backup)
            self._jobs = {}
            self._order = []

    async def add(self, job: Job) -> Job:
        async with self._lock:
            self._jobs[job.id] = job
            self._order.append(job.id)
            self._persist()
            return job

    async def list(
        self,
        status: Optional[JobStatus] = None,
        modality: Optional[str] = None,
        assignee: Optional[str] = None,
    ) -> List[Job]:
        async with self._lock:
            jobs = [self._jobs[job_id] for job_id in self._order]
            if status:
                jobs = [job for job in jobs if job.status == status]
            if modality:
                jobs = [job for job in jobs if job.modality == modality]
            if assignee:
                jobs = [job for job in jobs if job.assignee == assignee]
            return jobs

    async def get(self, job_id: str) -> Job:
        async with self._lock:
            job = self._jobs.get(job_id)
            if not job:
                raise KeyError(job_id)
            return job

    async def update(self, job_id: str, **fields) -> Job:
        async with self._lock:
            job = self._jobs.get(job_id)
            if not job:
                raise KeyError(job_id)
            for key, value in fields.items():
                if hasattr(job, key):
                    setattr(job, key, value)
            job.updated_at = now_ts()
            self._persist()
            return job

    async def claim(self, worker_id: str, modalities: Optional[List[str]], routes: Optional[List[str]]) -> Optional[Job]:
        preferred_routes = None
        if modalities:
            preferred_routes = {route_for_modality(mod) for mod in modalities if mod in SUPPORTED_MODALITIES}
        if routes:
            preferred_routes = set(routes) if preferred_routes is None else preferred_routes & set(routes)
        async with self._lock:
            for job_id in self._order:
                job = self._jobs[job_id]
                if job.status != JobStatus.queued:
                    continue
                if modalities and job.modality not in modalities:
                    continue
                if preferred_routes and job.route not in preferred_routes:
                    continue
                job.status = JobStatus.in_progress
                job.assignee = worker_id
                job.updated_at = now_ts()
                self._persist()
                return job
        return None

    async def requeue(self, job_id: str) -> Job:
        async with self._lock:
            job = self._jobs.get(job_id)
            if not job:
                raise KeyError(job_id)
            job.status = JobStatus.queued
            job.assignee = None
            job.error = None
            job.result_path = None
            job.updated_at = now_ts()
            self._persist()
            return job

    def _persist(self) -> None:
        payload = {
            "jobs": [job.to_dict() for job in self._jobs.values()],
            "order": self._order,
            "updated_at": now_ts(),
        }
        tmp = self._path.with_suffix(".tmp")
        tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(self._path)


def _write_telemetry(entry: TelemetryPayload) -> None:
    if not TELEMETRY_ENABLED:
        return
    TELEMETRY_LOG.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "ts": entry.ts or now_ts(),
        "event": entry.event,
        "payload": entry.payload,
        "source": entry.source or "desktop",
        "version": entry.version or _app_version(),
    }
    try:
        with TELEMETRY_LOG.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(payload, ensure_ascii=False) + "\n")
    except Exception:
        # Telemetry failures should not crash the app; swallow silently.
        pass


class JobCreate(BaseModel):
    prompt: str
    modality: Optional[str] = None
    submitter: str = "unknown"
    target_dir: Optional[str] = None
    payload: Dict[str, object] = Field(default_factory=dict)


class JobResponse(BaseModel):
    id: str
    prompt: str
    modality: str
    route: str
    status: JobStatus
    submitter: str
    assignee: Optional[str]
    target_dir: Optional[str]
    result_path: Optional[str]
    error: Optional[str]
    created_at: float
    updated_at: float
    payload: Dict[str, object]


class JobListResponse(BaseModel):
    job_ids: List[str]
    jobs: List[JobResponse]


class JobBatchCreate(BaseModel):
    jobs: List[JobCreate]


class ClaimRequest(BaseModel):
    worker_id: str
    modalities: Optional[List[str]] = None
    routes: Optional[List[str]] = None


class CompletionPayload(BaseModel):
    worker_id: str
    result_path: Optional[str] = None
    notes: Optional[str] = None


class TelemetryPayload(BaseModel):
    event: str
    payload: Dict[str, object] = Field(default_factory=dict)
    ts: Optional[float] = None
    source: Optional[str] = None
    version: Optional[str] = None


class FailurePayload(BaseModel):
    worker_id: str
    error: str


class TestConnectionPayload(BaseModel):
    modality: str
    api_key: Optional[str] = None
    endpoint: Optional[str] = None
    headers: Optional[Dict[str, str]] = None


class StatsResponse(BaseModel):
    totals: Dict[str, int]
    queued: Dict[str, int]
    in_progress: Dict[str, int]
    completed: Dict[str, int]
    failed: Dict[str, int]


def get_store() -> JobStore:
    global _JOB_STORE  # type: ignore
    try:
        return _JOB_STORE  # type: ignore
    except NameError:
        _JOB_STORE = JobStore(DATA_FILE)
        return _JOB_STORE


app = FastAPI(title="Prompt Orchestrator")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


async def _create_job(store: JobStore, payload: JobCreate) -> Job:
    prompt_text = payload.prompt.strip()
    if not prompt_text:
        raise HTTPException(status_code=400, detail="Prompt cannot be empty.")
    modality_input = payload.modality.lower() if payload.modality else None
    modality = modality_input or classify_prompt(prompt_text)
    if modality not in SUPPORTED_MODALITIES:
        raise HTTPException(status_code=400, detail=f"Unsupported modality '{modality}'")
    plan = read_plan_from_env()
    if modality == "video" and not has_capability_video(plan):
        raise HTTPException(status_code=403, detail="upgrade_required: video")
    if modality == "animation" and not has_capability_animation(plan):
        raise HTTPException(status_code=403, detail="upgrade_required: animation")
    route = route_for_modality(modality)
    job = Job(
        id=secrets.token_hex(8),
        prompt=prompt_text,
        modality=modality,
        route=route,
        payload=payload.payload,
        status=JobStatus.queued,
        submitter=payload.submitter,
        assignee=None,
        target_dir=payload.target_dir,
        result_path=None,
        error=None,
        created_at=now_ts(),
        updated_at=now_ts(),
    )
    await store.add(job)
    return job


def _split_prompts(text: str) -> List[str]:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if len(lines) > 1:
        return lines
    single = text.strip()
    return [single] if single else []


def _normalize_job_input(item: object) -> List[JobCreate]:
    if isinstance(item, JobCreate):
        payload = item.model_dump() if hasattr(item, "model_dump") else item.dict()
        return _normalize_job_input(payload)
    if isinstance(item, str):
        prompts = _split_prompts(item)
        if not prompts:
            raise ValueError("Prompt cannot be empty.")
        return [JobCreate(prompt=prompt) for prompt in prompts]
    if isinstance(item, dict):
        prompt_value = item.get("prompt")
        if prompt_value is None or not isinstance(prompt_value, str):
            raise ValueError("Each job requires a 'prompt' string.")
        prompts = _split_prompts(prompt_value)
        if not prompts:
            raise ValueError("Prompt cannot be empty.")
        # Allow unknown keys by filtering to JobCreate fields.
        allowed = {"prompt", "modality", "submitter", "target_dir", "payload"}
        filtered = {key: value for key, value in item.items() if key in allowed and key != "prompt"}
        return [JobCreate(prompt=prompt, **filtered) for prompt in prompts]
    raise ValueError(f"Unsupported job entry type: {type(item).__name__}")


def _coerce_job_creates(payload: object) -> List[JobCreate]:
    jobs: List[JobCreate] = []
    if isinstance(payload, list):
        for item in payload:
            jobs.extend(_normalize_job_input(item))
    else:
        jobs.extend(_normalize_job_input(payload))
    if not jobs:
        raise ValueError("No valid prompts provided.")
    return jobs


async def _jobs_from_upload(file: UploadFile) -> List[JobCreate]:
    raw = await file.read()
    text = raw.decode("utf-8")
    try:
        payload = json.loads(text)
        if isinstance(payload, dict):
            payload = [payload]
        if not isinstance(payload, list):
            raise ValueError("Uploaded JSON must be an object or array.")
        jobs: List[JobCreate] = []
        for item in payload:
            jobs.extend(_normalize_job_input(item))
        if not jobs:
            raise ValueError("No valid prompts found in uploaded file.")
        return jobs
    except json.JSONDecodeError:
        jobs: List[JobCreate] = []
        for line in text.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                # treat as raw prompt text
                obj = {"prompt": line}
            jobs.extend(_normalize_job_input(obj))
        if not jobs:
            raise ValueError("No valid prompts found in uploaded file.")
        return jobs


@app.get("/")
async def root() -> Dict[str, str]:
    return {"status": "ok", "message": "Prompt Orchestrator API"}


@app.get("/health")
async def health() -> Dict[str, str]:
    payload = {"status": "ok"}
    version = _app_version()
    if version:
        payload["version"] = version
    return payload


@app.post("/telemetry")
async def telemetry(payload: TelemetryPayload) -> Dict[str, str]:
    if not TELEMETRY_ENABLED:
        return {"status": "disabled"}
    _write_telemetry(payload)
    return {"status": "ok"}


@app.post("/jobs", response_model=JobResponse | JobListResponse)
async def create_job(payload: object = Body(...), store: JobStore = Depends(get_store)):
    try:
        job_inputs = _coerce_job_creates(payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    created_jobs: List[Job] = []
    for item in job_inputs:
        job = await _create_job(store, item)
        created_jobs.append(job)

    responses = [JobResponse(**job.to_dict()) for job in created_jobs]
    if len(responses) == 1:
        return responses[0]
    return JobListResponse(job_ids=[job.id for job in created_jobs], jobs=responses)


@app.post("/test-connection")
async def test_connection(payload: TestConnectionPayload) -> JSONResponse:
    api_key = (payload.api_key or "").strip()
    endpoint = (payload.endpoint or "").strip()
    if not api_key or not endpoint:
        return JSONResponse(status_code=400, content={"error": "missing_configuration"})

    headers = _normalize_test_headers(api_key, payload.headers)
    response, error = _probe_endpoint(endpoint, headers)
    code = _map_probe_response(response, error)
    if code == "ok":
        return JSONResponse(status_code=200, content={"status": "ok"})

    status_map = {
        "invalid_key": 401,
        "insufficient_credit": 402,
        "rate_limited": 429,
        "endpoint_unreachable": 502,
        "unknown_error": 520,
    }
    return JSONResponse(status_code=status_map.get(code, 500), content={"error": code})


@app.post("/jobs/batch", response_model=JobListResponse)
async def create_jobs_batch(payload: JobBatchCreate, store: JobStore = Depends(get_store)) -> JobListResponse:
    created_jobs: List[Job] = []
    try:
        for item in payload.jobs:
            for job_input in _normalize_job_input(item):
                created_jobs.append(await _create_job(store, job_input))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    responses = [JobResponse(**job.to_dict()) for job in created_jobs]
    return JobListResponse(job_ids=[job.id for job in created_jobs], jobs=responses)


@app.post("/jobs/upload", response_model=JobListResponse)
async def upload_jobs_jsonl(
    file: UploadFile = File(...),
    default_submitter: str = Body("upload"),  # used if entries omit submitter
    store: JobStore = Depends(get_store),
) -> JobListResponse:
    try:
        jobs = await _jobs_from_upload(file)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    created: List[Job] = []
    for item in jobs:
        if not item.submitter or item.submitter == "unknown":
            item.submitter = default_submitter
        job = await _create_job(store, item)
        created.append(job)
    responses = [JobResponse(**job.to_dict()) for job in created]
    return JobListResponse(job_ids=[job.id for job in created], jobs=responses)


@app.get("/jobs", response_model=JobListResponse)
async def list_jobs(
    status: Optional[JobStatus] = None,
    modality: Optional[str] = None,
    assignee: Optional[str] = None,
    store: JobStore = Depends(get_store),
) -> JobListResponse:
    jobs = await store.list(status=status, modality=modality, assignee=assignee)
    responses = [JobResponse(**job.to_dict()) for job in jobs]
    return JobListResponse(job_ids=[job.id for job in jobs], jobs=responses)


@app.get("/jobs/{job_id}", response_model=JobResponse)
async def get_job(job_id: str, store: JobStore = Depends(get_store)) -> JobResponse:
    try:
        job = await store.get(job_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Job not found")
    return JobResponse(**job.to_dict())


@app.post("/jobs/claim", response_model=Optional[JobResponse])
async def claim_job(payload: ClaimRequest, store: JobStore = Depends(get_store)) -> Optional[JobResponse]:
    modalities = payload.modalities
    if modalities:
        bad = [m for m in modalities if m not in SUPPORTED_MODALITIES]
        if bad:
            raise HTTPException(status_code=400, detail=f"Unsupported modalities: {bad}")
    routes = payload.routes
    if routes:
        bad_routes = [r for r in routes if r not in SUPPORTED_ROUTES]
        if bad_routes:
            raise HTTPException(status_code=400, detail=f"Unsupported routes: {bad_routes}")
    job = await store.claim(payload.worker_id, modalities, routes)
    return JobResponse(**job.to_dict()) if job else None


@app.post("/jobs/{job_id}/complete", response_model=JobResponse)
async def complete_job(job_id: str, payload: CompletionPayload, store: JobStore = Depends(get_store)) -> JobResponse:
    try:
        job = await store.get(job_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.status != JobStatus.in_progress:
        raise HTTPException(status_code=400, detail="Job not in progress")
    if job.assignee and job.assignee != payload.worker_id:
        raise HTTPException(status_code=403, detail="Worker mismatch")
    job = await store.update(
        job_id,
        status=JobStatus.completed,
        assignee=payload.worker_id,
        result_path=payload.result_path,
        error=None,
    )
    if payload.notes:
        job.payload.setdefault("notes", payload.notes)
    return JobResponse(**job.to_dict())


@app.post("/jobs/{job_id}/fail", response_model=JobResponse)
async def fail_job(job_id: str, payload: FailurePayload, store: JobStore = Depends(get_store)) -> JobResponse:
    try:
        job = await store.get(job_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.status != JobStatus.in_progress:
        raise HTTPException(status_code=400, detail="Job not in progress")
    if job.assignee and job.assignee != payload.worker_id:
        raise HTTPException(status_code=403, detail="Worker mismatch")
    job = await store.update(
        job_id,
        status=JobStatus.failed,
        assignee=payload.worker_id,
        error=payload.error,
    )
    return JobResponse(**job.to_dict())


@app.post("/jobs/{job_id}/retry", response_model=JobResponse)
async def retry_job(job_id: str, store: JobStore = Depends(get_store)) -> JobResponse:
    try:
        job = await store.requeue(job_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Job not found")
    return JobResponse(**job.to_dict())


@app.get("/stats", response_model=StatsResponse)
async def stats(store: JobStore = Depends(get_store)) -> StatsResponse:
    jobs = await store.list()
    totals = {status.value: 0 for status in JobStatus}
    modality_totals = {modality: {status.value: 0 for status in JobStatus} for modality in SUPPORTED_MODALITIES}
    for job in jobs:
        totals[job.status.value] += 1
        modality_key = job.modality if job.modality in modality_totals else "auto"
        if modality_key not in modality_totals:
            modality_totals[modality_key] = {status.value: 0 for status in JobStatus}
        modality_totals[modality_key][job.status.value] += 1
    queued = {m: counts[JobStatus.queued.value] for m, counts in modality_totals.items()}
    in_progress = {m: counts[JobStatus.in_progress.value] for m, counts in modality_totals.items()}
    completed = {m: counts[JobStatus.completed.value] for m, counts in modality_totals.items()}
    failed = {m: counts[JobStatus.failed.value] for m, counts in modality_totals.items()}
    return StatsResponse(
        totals=totals,
        queued=queued,
        in_progress=in_progress,
        completed=completed,
        failed=failed,
    )
