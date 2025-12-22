#!/usr/bin/env python3
"""FastAPI server for Prompt Orchestrator (Windows-first)."""

from __future__ import annotations

import asyncio
import json
import os
from typing import Dict, List, Optional, Tuple

from fastapi import BackgroundTasks, Body, Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import requests

from pathlib import Path
from . import ROOT, DATA_DIR
from .classifier import normalize_modality
from .entitlements import read_plan_from_env, has_capability_animation, has_capability_video
from .jobs import Job, JobQueue, JobStatus, ManifestWriter
from .pipeline import PromptPipeline
from .presets import PresetStore

# Use writable queue path; default to Downloads/PromptOrchestrator/data/queue_state.json
STATE_PATH = Path(os.environ.get("PO_QUEUE_PATH", DATA_DIR / "queue_state.json"))


def get_queue() -> JobQueue:
    return JobQueue(STATE_PATH)


def get_pipeline() -> PromptPipeline:
    return PromptPipeline(PresetStore())


def get_manifest() -> ManifestWriter:
    return ManifestWriter()


def _upgrade_required(feature: str) -> JSONResponse:
    return JSONResponse(status_code=403, content={"error": "upgrade_required", "feature": feature})


class JobCreate(BaseModel):
    prompt: str
    modality: Optional[str] = None
    preset: Optional[str] = None
    submitter: str = "api"
    target_dir: Optional[str] = None
    payload: Dict[str, object] = Field(default_factory=dict)
    route: Optional[str] = None


class JobResponse(BaseModel):
    id: str
    prompt: str
    modality: str
    route: str
    preset: Optional[str]
    submitter: str
    assignee: Optional[str]
    target_dir: Optional[str]
    status: str
    result_path: Optional[str] = None
    error: Optional[str] = None
    payload: Dict[str, object]


class JobListResponse(BaseModel):
    job_ids: List[str]
    jobs: List[JobResponse]


class ClaimRequest(BaseModel):
    worker_id: str
    modalities: Optional[List[str]] = None
    routes: Optional[List[str]] = None


class CompletionPayload(BaseModel):
    worker_id: str
    result_path: Optional[str] = None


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


app = FastAPI(title="Prompt Orchestrator Windows API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _normalize_input(payload: object) -> List[JobCreate]:
    if isinstance(payload, list):
        jobs: List[JobCreate] = []
        for item in payload:
            jobs.extend(_normalize_input(item))
        return jobs
    if isinstance(payload, dict):
        prompt = payload.get("prompt")
        if not prompt or not isinstance(prompt, str):
            raise ValueError("Each job requires a prompt string.")
        lines = [line.strip() for line in prompt.splitlines() if line.strip()]
        prompts = lines if len(lines) > 1 else [prompt.strip()]
        return [
            JobCreate(
                prompt=prompt_text,
                modality=payload.get("modality"),
                preset=payload.get("preset"),
                submitter=payload.get("submitter", "api"),
                target_dir=payload.get("target_dir"),
                payload=payload.get("payload", {}),
                route=payload.get("route"),
            )
            for prompt_text in prompts
        ]
    if isinstance(payload, str):
        lines = [line.strip() for line in payload.splitlines() if line.strip()]
        prompts = lines if len(lines) > 1 else [payload.strip()]
        return [JobCreate(prompt=item) for item in prompts]
    raise ValueError("Unsupported payload type. Send string, object, or list.")


def _job_to_response(job: Job, pipeline: PromptPipeline) -> JobResponse:
    modality = normalize_modality(job.modality, job.prompt)
    route = job.route or pipeline.route_for(modality)
    return JobResponse(
        id=job.id,
        prompt=job.prompt,
        modality=modality,
        route=route,
        preset=job.preset,
        submitter=job.submitter,
        assignee=job.assignee,
        target_dir=job.target_dir,
        status=job.status.value,
        result_path=job.result_path,
        error=job.error,
        payload=job.payload,
    )


def _normalize_test_headers(api_key: str, headers: Optional[Dict[str, str]]) -> Dict[str, str]:
    merged: Dict[str, str] = {}
    if api_key:
        merged["Authorization"] = f"Bearer {api_key}"
    if headers:
        for key, value in headers.items():
            if key and value:
                merged[str(key)] = str(value)
    return merged


def _probe_endpoint(endpoint: str, headers: Dict[str, str]) -> Tuple[Optional[requests.Response], Optional[Exception]]:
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


async def _process_job(job: Job, queue: JobQueue, pipeline: PromptPipeline, manifest: ManifestWriter) -> None:
    try:
        result = pipeline.process(job, preset_name=job.preset)
        queue.mark_complete(job.id, result_path=str(result.output_path))
        manifest.append(result.manifest_entry)
    except Exception as exc:  # noqa: BLE001
        queue.mark_failed(job.id, worker_id=None, error=str(exc))


@app.get("/")
async def root() -> Dict[str, str]:
    return {"status": "ok", "message": "Prompt Orchestrator backend is running", "health": "/health"}


@app.get("/health")
async def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.post("/jobs", response_model=JobResponse | JobListResponse)
async def create_jobs(
    background_tasks: BackgroundTasks,
    payload: object = Body(...),
    queue: JobQueue = Depends(get_queue),
    pipeline: PromptPipeline = Depends(get_pipeline),
    manifest: ManifestWriter = Depends(get_manifest),
):
    process_mode = os.getenv("PO_PROCESS_MODE", "pipeline").lower()
    try:
        entries = _normalize_input(payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    created: List[JobResponse] = []
    plan = read_plan_from_env()
    for item in entries:
        modality = normalize_modality(item.modality, item.prompt)
        if modality == "video" and not has_capability_video(plan):
            return _upgrade_required("video")
        if modality == "animation" and not has_capability_animation(plan):
            return _upgrade_required("animation")
        route = item.route or pipeline.route_for(modality)
        job = queue.enqueue(
            item.prompt,
            modality=modality,
            route=route,
            preset=item.preset,
            submitter=item.submitter,
            target_dir=item.target_dir,
            payload=item.payload,
        )
        if process_mode == "pipeline":
            background_tasks.add_task(_process_job, job, queue, pipeline, manifest)
        created.append(_job_to_response(job, pipeline))

    if len(created) == 1:
        return created[0]
    return JobListResponse(job_ids=[job.id for job in created], jobs=created)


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


@app.get("/jobs", response_model=JobListResponse)
async def list_jobs(queue: JobQueue = Depends(get_queue), pipeline: PromptPipeline = Depends(get_pipeline)) -> JobListResponse:
    jobs = [_job_to_response(job, pipeline) for job in queue.list()]
    return JobListResponse(job_ids=[job.id for job in jobs], jobs=jobs)


@app.get("/jobs/{job_id}", response_model=JobResponse)
async def get_job(job_id: str, queue: JobQueue = Depends(get_queue), pipeline: PromptPipeline = Depends(get_pipeline)) -> JobResponse:
    try:
        job = queue.get(job_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Job not found")
    return _job_to_response(job, pipeline)


@app.post("/jobs/{job_id}/retry", response_model=JobResponse)
async def retry_job(
    job_id: str,
    background_tasks: BackgroundTasks,
    queue: JobQueue = Depends(get_queue),
    pipeline: PromptPipeline = Depends(get_pipeline),
    manifest: ManifestWriter = Depends(get_manifest),
) -> JobResponse:
    try:
        job = queue.requeue(job_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Job not found")
    background_tasks.add_task(_process_job, job, queue, pipeline, manifest)
    return _job_to_response(job, pipeline)


@app.post("/jobs/claim", response_model=Optional[JobResponse])
async def claim_job(payload: ClaimRequest, queue: JobQueue = Depends(get_queue), pipeline: PromptPipeline = Depends(get_pipeline)) -> Optional[JobResponse]:
    job = queue.claim(payload.worker_id, modalities=payload.modalities, routes=payload.routes)
    return _job_to_response(job, pipeline) if job else None


@app.post("/jobs/{job_id}/complete", response_model=JobResponse)
async def complete_job(job_id: str, payload: CompletionPayload, queue: JobQueue = Depends(get_queue), pipeline: PromptPipeline = Depends(get_pipeline)) -> JobResponse:
    try:
        job = queue.get(job_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.status != JobStatus.in_progress:
        raise HTTPException(status_code=400, detail="Job not in progress")
    updated = queue.mark_complete(job_id, worker_id=payload.worker_id, result_path=payload.result_path)
    return _job_to_response(updated, pipeline)


@app.post("/jobs/{job_id}/fail", response_model=JobResponse)
async def fail_job(job_id: str, payload: FailurePayload, queue: JobQueue = Depends(get_queue), pipeline: PromptPipeline = Depends(get_pipeline)) -> JobResponse:
    try:
        job = queue.get(job_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.status != JobStatus.in_progress:
        raise HTTPException(status_code=400, detail="Job not in progress")
    updated = queue.mark_failed(job_id, worker_id=payload.worker_id, error=payload.error)
    return _job_to_response(updated, pipeline)


@app.get("/stats", response_model=StatsResponse)
async def stats(queue: JobQueue = Depends(get_queue)) -> StatsResponse:
    jobs = queue.list()
    totals = {status.value: 0 for status in JobStatus}
    modality_totals: Dict[str, Dict[str, int]] = {}
    for job in jobs:
        totals[job.status.value] += 1
        modality_totals.setdefault(job.modality, {status.value: 0 for status in JobStatus})
        modality_totals[job.modality][job.status.value] += 1
    queued = {m: counts[JobStatus.queued.value] for m, counts in modality_totals.items()}
    in_progress = {m: counts[JobStatus.in_progress.value] for m, counts in modality_totals.items()}
    completed = {m: counts[JobStatus.completed.value] for m, counts in modality_totals.items()}
    failed = {m: counts[JobStatus.failed.value] for m, counts in modality_totals.items()}
    return StatsResponse(totals=totals, queued=queued, in_progress=in_progress, completed=completed, failed=failed)


def main() -> None:
    import uvicorn

    uvicorn.run("prompt_orchestrator.server:app", host="0.0.0.0", port=8070, reload=False)


if __name__ == "__main__":
    main()
