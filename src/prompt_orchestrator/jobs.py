"""Job queue + manifest utilities for Prompt Orchestrator."""

from __future__ import annotations

import csv
import json
import threading
import time
import uuid
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path
from typing import Dict, Iterable, List, Optional

from . import LOG_DIR, SAMPLES_DIR
from .classifier import normalize_modality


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
    route: Optional[str]
    preset: Optional[str]
    submitter: str
    assignee: Optional[str]
    target_dir: Optional[str]
    payload: Dict[str, object]
    status: JobStatus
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
        prompt = str(payload["prompt"])
        raw_modality = payload.get("modality", "auto")
        return cls(
            id=str(payload["id"]),
            prompt=prompt,
            modality=normalize_modality(str(raw_modality), prompt),
            route=payload.get("route"),
            preset=payload.get("preset"),
            submitter=str(payload.get("submitter", "unknown")),
            assignee=payload.get("assignee"),
            target_dir=payload.get("target_dir"),
            payload=payload.get("payload", {}) or {},
            status=JobStatus(payload.get("status", "queued")),
            result_path=payload.get("result_path"),
            error=payload.get("error"),
            created_at=float(payload.get("created_at", time.time())),
            updated_at=float(payload.get("updated_at", time.time())),
        )


class JobQueue:
    def __init__(self, state_path: Path):
        self.state_path = state_path
        self._lock = threading.RLock()
        self._jobs: Dict[str, Job] = {}
        self._order: List[str] = []
        self._load()

    def _load(self) -> None:
        if not self.state_path.exists():
            return
        try:
            data = json.loads(self.state_path.read_text(encoding="utf-8"))
        except Exception:
            return
        jobs = data.get("jobs", [])
        order = data.get("order", [])
        self._jobs = {item["id"]: Job.from_dict(item) for item in jobs}
        self._order = [item for item in order if item in self._jobs] + [
            job_id for job_id in self._jobs if job_id not in order
        ]

    def _persist(self) -> None:
        payload = {"jobs": [job.to_dict() for job in self._jobs.values()], "order": self._order, "updated_at": time.time()}
        tmp = self.state_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        tmp.replace(self.state_path)

    def enqueue(
        self,
        prompt: str,
        modality: str = "auto",
        route: Optional[str] = None,
        preset: Optional[str] = None,
        submitter: str = "cli",
        target_dir: Optional[str] = None,
        payload: Optional[Dict[str, object]] = None,
    ) -> Job:
        normalized_modality = normalize_modality(modality, prompt)
        job = Job(
            id=uuid.uuid4().hex[:12],
            prompt=prompt.strip(),
            modality=normalized_modality,
            route=route,
            preset=preset,
            submitter=submitter,
            assignee=None,
            target_dir=target_dir,
            payload=payload or {},
            status=JobStatus.queued,
            result_path=None,
            error=None,
            created_at=time.time(),
            updated_at=time.time(),
        )
        with self._lock:
            self._jobs[job.id] = job
            self._order.append(job.id)
            self._persist()
        return job

    def list(self, status: Optional[JobStatus] = None) -> List[Job]:
        with self._lock:
            jobs = [self._jobs[job_id] for job_id in self._order]
            if status:
                jobs = [job for job in jobs if job.status == status]
            return jobs

    def get(self, job_id: str) -> Job:
        with self._lock:
            job = self._jobs.get(job_id)
            if not job:
                raise KeyError(job_id)
            return job

    def claim(self, worker_id: str, modalities: Optional[List[str]] = None, routes: Optional[List[str]] = None) -> Optional[Job]:
        with self._lock:
            for job_id in self._order:
                job = self._jobs[job_id]
                if job.status != JobStatus.queued:
                    continue
                if modalities and job.modality not in modalities:
                    continue
                if routes and job.route and job.route not in routes:
                    continue
                job.status = JobStatus.in_progress
                job.assignee = worker_id
                job.updated_at = time.time()
                self._persist()
                return job
        return None

    def mark_complete(self, job_id: str, worker_id: Optional[str] = None, result_path: Optional[str] = None) -> Job:
        with self._lock:
            job = self._jobs.get(job_id)
            if not job:
                raise KeyError(job_id)
            job.status = JobStatus.completed
            if worker_id:
                job.assignee = worker_id
            job.result_path = result_path
            job.error = None
            job.updated_at = time.time()
            self._persist()
            return job

    def mark_failed(self, job_id: str, worker_id: Optional[str], error: str) -> Job:
        with self._lock:
            job = self._jobs.get(job_id)
            if not job:
                raise KeyError(job_id)
            job.status = JobStatus.failed
            if worker_id:
                job.assignee = worker_id
            job.error = error
            job.updated_at = time.time()
            self._persist()
            return job

    def requeue(self, job_id: str) -> Job:
        with self._lock:
            job = self._jobs.get(job_id)
            if not job:
                raise KeyError(job_id)
            job.status = JobStatus.queued
            job.error = None
            job.result_path = None
            job.updated_at = time.time()
            self._persist()
            return job


class ManifestWriter:
    def __init__(self, manifest_dir: Optional[Path] = None):
        base = manifest_dir or (SAMPLES_DIR / "manifests")
        self.json_path = base / "jobs_manifest.json"
        self.csv_path = base / "jobs_manifest.csv"
        base.mkdir(parents=True, exist_ok=True)
        if not self.json_path.exists():
            self.json_path.write_text("[]", encoding="utf-8")
        if not self.csv_path.exists():
            self.csv_path.write_text("id,prompt,modality,route,preset,output_path,timestamp\n", encoding="utf-8")

    def append(self, entry: Dict[str, object]) -> None:
        # JSON manifest
        try:
            existing = json.loads(self.json_path.read_text(encoding="utf-8"))
            if not isinstance(existing, list):
                existing = []
        except Exception:
            existing = []
        existing.append(entry)
        self.json_path.write_text(json.dumps(existing, indent=2), encoding="utf-8")

        # CSV manifest
        fieldnames = ["id", "prompt", "modality", "route", "preset", "output_path", "timestamp"]
        with self.csv_path.open("a", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writerow({key: entry.get(key, "") for key in fieldnames})


class WatchFolder:
    """Lightweight polling watch-folder to enqueue new prompt files."""

    def __init__(self, folder: Path, queue: JobQueue, on_enqueued=None):
        self.folder = folder
        self.queue = queue
        self.on_enqueued = on_enqueued
        self.seen: set[Path] = set()
        self.folder.mkdir(parents=True, exist_ok=True)
        self.log_path = LOG_DIR / "watch_folder.log"

    def scan_once(self, modality: str = "auto", preset: Optional[str] = None) -> List[Job]:
        jobs: List[Job] = []
        for path in self.folder.glob("*.txt"):
            if path in self.seen:
                continue
            text = path.read_text(encoding="utf-8").strip()
            if not text:
                continue
            normalized_modality = normalize_modality(modality, text)
            job = self.queue.enqueue(text, modality=normalized_modality, preset=preset, submitter="watch-folder")
            self.seen.add(path)
            if self.on_enqueued:
                try:
                    self.on_enqueued(job)
                except Exception:
                    # Keep watching even if callback fails.
                    pass
            jobs.append(job)
        return jobs

    def start(self, interval: float = 2.0, iterations: Optional[int] = None, modality: str = "auto", preset: Optional[str] = None) -> None:
        loops = 0
        while True:
            self.scan_once(modality=modality, preset=preset)
            loops += 1
            if iterations is not None and loops >= iterations:
                break
            time.sleep(interval)
