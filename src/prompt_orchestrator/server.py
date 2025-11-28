#!/usr/bin/env python3
"""FastAPI server for Prompt Orchestrator (Windows-first)."""

from __future__ import annotations

import asyncio
import json
from typing import Dict, List, Optional

from fastapi import BackgroundTasks, Body, Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from . import ROOT
from .jobs import Job, JobQueue, JobStatus, ManifestWriter
from .pipeline import PromptPipeline
from .presets import PresetStore

STATE_PATH = ROOT / "data" / "queue_state_windows.json"


def get_queue() -> JobQueue:
    return JobQueue(STATE_PATH)


def get_pipeline() -> PromptPipeline:
    return PromptPipeline(PresetStore())


def get_manifest() -> ManifestWriter:
    return ManifestWriter()


class JobCreate(BaseModel):
    prompt: str
    modality: Optional[str] = None
    preset: Optional[str] = None
    submitter: str = "api"
    target_dir: Optional[str] = None
    payload: Dict[str, object] = Field(default_factory=dict)


class JobResponse(BaseModel):
    id: str
    prompt: str
    modality: str
    route: str
    preset: Optional[str]
    submitter: str
    target_dir: Optional[str]
    status: str
    result_path: Optional[str] = None
    error: Optional[str] = None
    payload: Dict[str, object]


class JobListResponse(BaseModel):
    job_ids: List[str]
    jobs: List[JobResponse]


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
        return [JobCreate(prompt=prompt_text, modality=payload.get("modality"), preset=payload.get("preset"), submitter=payload.get("submitter", "api"), target_dir=payload.get("target_dir"), payload=payload.get("payload", {})) for prompt_text in prompts]
    if isinstance(payload, str):
        lines = [line.strip() for line in payload.splitlines() if line.strip()]
        prompts = lines if len(lines) > 1 else [payload.strip()]
        return [JobCreate(prompt=item) for item in prompts]
    raise ValueError("Unsupported payload type. Send string, object, or list.")


def _job_to_response(job: Job, pipeline: PromptPipeline) -> JobResponse:
    modality = job.modality or pipeline.classify(job.prompt)
    route = pipeline.route_for(modality)
    return JobResponse(
        id=job.id,
        prompt=job.prompt,
        modality=modality,
        route=route,
        preset=job.preset,
        submitter=job.submitter,
        target_dir=job.target_dir,
        status=job.status.value,
        result_path=job.result_path,
        error=job.error,
        payload=job.payload,
    )


async def _process_job(job: Job, queue: JobQueue, pipeline: PromptPipeline, manifest: ManifestWriter) -> None:
    try:
        result = pipeline.process(job, preset_name=job.preset)
        queue.mark_complete(job.id, result_path=str(result.output_path))
        manifest.append(result.manifest_entry)
    except Exception as exc:  # noqa: BLE001
        queue.mark_failed(job.id, error=str(exc))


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
    try:
        entries = _normalize_input(payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    created: List[JobResponse] = []
    for item in entries:
        modality = item.modality or pipeline.classify(item.prompt)
        job = queue.enqueue(
            item.prompt,
            modality=modality,
            preset=item.preset,
            submitter=item.submitter,
            target_dir=item.target_dir,
            payload=item.payload,
        )
        # Process asynchronously so the API returns quickly.
        background_tasks.add_task(_process_job, job, queue, pipeline, manifest)
        created.append(_job_to_response(job, pipeline))

    if len(created) == 1:
        return created[0]
    return JobListResponse(job_ids=[job.id for job in created], jobs=created)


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


def main() -> None:
    import uvicorn

    uvicorn.run("prompt_orchestrator.server:app", host="0.0.0.0", port=8070, reload=False)


if __name__ == "__main__":
    main()
