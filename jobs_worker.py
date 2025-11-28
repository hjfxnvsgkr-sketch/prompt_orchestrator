#!/usr/bin/env python3
"""Sequential worker for Prompt Orchestrator (macOS-friendly).

Pulls jobs via /jobs/claim, dispatches to external AI services based on the
`route` field, then marks the job complete or failed. Designed to run single-
threaded to preserve order and respect external rate limits.
"""

from __future__ import annotations

import argparse
import logging
import os
import sys
import time
from typing import Callable, Dict, Iterable, List, Optional

import requests

try:
    from tools.prompt_orchestrator.classifier import route_for_modality
except ImportError:
    from classifier import route_for_modality

API_TIMEOUT = 60
DEFAULT_SLEEP = 3.0
LOG_PATH = os.environ.get("PO_WORKER_LOG", "jobs_worker.log")


def setup_logging() -> logging.Logger:
    logger = logging.getLogger("jobs_worker")
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
    stream = logging.StreamHandler(sys.stdout)
    stream.setFormatter(formatter)
    logger.addHandler(stream)
    try:
        file_handler = logging.FileHandler(LOG_PATH)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    except OSError:
        logger.warning("Could not open log file %s; continuing with console only.", LOG_PATH)
    return logger


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Process Prompt Orchestrator jobs sequentially.", formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument("--host", default="http://localhost:8060", help="Orchestrator base URL.")
    parser.add_argument("--worker-id", "-w", required=True, help="Unique worker identifier.")
    parser.add_argument(
        "--modalities",
        help="Comma-separated modalities to accept (e.g., visual,audio).",
    )
    parser.add_argument(
        "--routes",
        help="Comma-separated routes to accept (e.g., image_orchestrator,audio_processing).",
    )
    parser.add_argument("--sleep", type=float, default=DEFAULT_SLEEP, help="Delay (s) when queue is empty.")
    parser.add_argument("--once", action="store_true", help="Claim and process at most one job.")
    parser.add_argument("--dry-run", action="store_true", help="Skip external API calls; mark complete with dummy IDs.")
    parser.add_argument(
        "--post-delay",
        type=float,
        default=0.0,
        help="Optional delay (s) after each job to respect rate limits.",
    )
    return parser.parse_args(argv)


def _split_csv(value: Optional[str]) -> Optional[List[str]]:
    if not value:
        return None
    return [item.strip() for item in value.split(",") if item.strip()]


def claim_job(
    base_url: str,
    worker_id: str,
    modalities: Optional[List[str]],
    routes: Optional[List[str]],
    session: Optional[requests.Session] = None,
) -> Optional[Dict[str, object]]:
    payload = {"worker_id": worker_id, "modalities": modalities, "routes": routes}
    client = session or requests
    resp = client.post(f"{base_url}/jobs/claim", json=payload, timeout=10)
    resp.raise_for_status()
    if not resp.text:
        return None
    data = resp.json()
    return data or None


def complete_job(
    base_url: str,
    worker_id: str,
    job_id: str,
    result_path: Optional[str],
    session: Optional[requests.Session] = None,
) -> None:
    payload = {"worker_id": worker_id, "result_path": result_path}
    client = session or requests
    resp = client.post(f"{base_url}/jobs/{job_id}/complete", json=payload, timeout=10)
    resp.raise_for_status()


def fail_job(
    base_url: str,
    worker_id: str,
    job_id: str,
    error: str,
    session: Optional[requests.Session] = None,
) -> None:
    payload = {"worker_id": worker_id, "error": error}
    client = session or requests
    resp = client.post(f"{base_url}/jobs/{job_id}/fail", json=payload, timeout=10)
    resp.raise_for_status()


def _post_external(endpoint: str, token: Optional[str], prompt: str) -> Dict[str, object]:
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    resp = requests.post(endpoint, json={"prompt": prompt}, headers=headers, timeout=API_TIMEOUT)
    resp.raise_for_status()
    return resp.json()


def send_to_image_ai(prompt: str, *, dry_run: bool = False) -> str:
    if dry_run:
        return f"dryrun-image-{int(time.time())}"
    endpoint = os.environ.get("IMAGE_AI_ENDPOINT", "https://api.leonardo.ai/v1/generations")
    token = os.environ.get("LEONARDO_API_KEY")
    if not token:
        raise RuntimeError("LEONARDO_API_KEY is not set.")
    data = _post_external(endpoint, token, prompt)
    return str(data.get("id") or data.get("generationId") or data)


def send_to_audio_ai(prompt: str, *, dry_run: bool = False) -> str:
    if dry_run:
        return f"dryrun-audio-{int(time.time())}"
    endpoint = os.environ.get("AUDIO_API_ENDPOINT", "https://api.audio.service/generate")
    token = os.environ.get("AUDIO_API_KEY")
    if not token:
        raise RuntimeError("AUDIO_API_KEY is not set.")
    data = _post_external(endpoint, token, prompt)
    return str(data.get("id") or data.get("jobId") or data)


def send_to_animation_ai(prompt: str, *, dry_run: bool = False) -> str:
    if dry_run:
        return f"dryrun-animation-{int(time.time())}"
    endpoint = os.environ.get("ANIMATION_API_ENDPOINT", "https://api.animation.service/generate")
    token = os.environ.get("ANIMATION_API_KEY")
    if not token:
        raise RuntimeError("ANIMATION_API_KEY is not set.")
    data = _post_external(endpoint, token, prompt)
    return str(data.get("id") or data.get("jobId") or data)


def send_to_video_ai(prompt: str, *, dry_run: bool = False) -> str:
    if dry_run:
        return f"dryrun-video-{int(time.time())}"
    endpoint = os.environ.get("VIDEO_API_ENDPOINT", "https://api.video.service/generate")
    token = os.environ.get("VIDEO_API_KEY")
    if not token:
        raise RuntimeError("VIDEO_API_KEY is not set.")
    data = _post_external(endpoint, token, prompt)
    return str(data.get("id") or data.get("jobId") or data)


def send_to_default_ai(prompt: str, *, dry_run: bool = False) -> str:
    if dry_run:
        return f"dryrun-default-{int(time.time())}"
    endpoint = os.environ.get("DEFAULT_AI_ENDPOINT", "https://api.generic.ai/generate")
    token = os.environ.get("DEFAULT_AI_KEY")
    if not token:
        raise RuntimeError("DEFAULT_AI_KEY is not set.")
    data = _post_external(endpoint, token, prompt)
    return str(data.get("id") or data.get("result") or data)


ROUTE_HANDLERS: Dict[str, Callable[..., str]] = {
    "image_orchestrator": send_to_image_ai,
    "audio_processing": send_to_audio_ai,
    "animation_processing": send_to_animation_ai,
    "video_processing": send_to_video_ai,
    "default": send_to_default_ai,
}


def dispatch_prompt(prompt: str, route: str, *, dry_run: bool = False) -> str:
    handler = ROUTE_HANDLERS.get(route, send_to_default_ai)
    return handler(prompt, dry_run=dry_run)


def process_job(
    base_url: str,
    worker_id: str,
    job: Dict[str, object],
    *,
    dry_run: bool,
    session: Optional[requests.Session],
    logger: logging.Logger,
) -> None:
    job_id = str(job["id"])
    prompt = str(job["prompt"])
    modality = str(job.get("modality") or "auto")
    route = str(job.get("route") or route_for_modality(modality))
    logger.info("Processing job %s (route=%s, modality=%s)", job_id, route, job.get("modality"))
    try:
        result = dispatch_prompt(prompt, route, dry_run=dry_run)
        complete_job(base_url, worker_id, job_id, result, session=session)
        logger.info("Job %s completed via %s -> result %s", job_id, route, result)
    except Exception as exc:  # noqa: BLE001 broad to ensure completion reporting
        error_msg = str(exc)
        logger.error("Job %s failed: %s", job_id, error_msg)
        fail_job(base_url, worker_id, job_id, error_msg, session=session)
        raise


def poll_once(
    base_url: str,
    worker_id: str,
    modalities: Optional[List[str]],
    routes: Optional[List[str]],
    *,
    dry_run: bool,
    session: Optional[requests.Session],
    logger: logging.Logger,
) -> bool:
    job = claim_job(base_url, worker_id, modalities, routes, session=session)
    if not job:
        return False
    process_job(base_url, worker_id, job, dry_run=dry_run, session=session, logger=logger)
    return True


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    logger = setup_logging()
    modalities = _split_csv(args.modalities)
    routes = _split_csv(args.routes)
    base_url = args.host.rstrip("/")

    session = requests.Session()

    logger.info(
        "Worker %s starting (host=%s, modalities=%s, routes=%s, dry_run=%s)",
        args.worker_id,
        base_url,
        modalities or "any",
        routes or "any",
        args.dry_run,
    )

    try:
        while True:
            try:
                found = poll_once(
                    base_url,
                    args.worker_id,
                    modalities,
                    routes,
                    dry_run=args.dry_run,
                    session=session,
                    logger=logger,
                )
            except requests.HTTPError as exc:
                logger.error("HTTP error during claim/process: %s", exc)
                found = False
            except Exception as exc:  # noqa: BLE001
                logger.error("Unexpected error: %s", exc)
                found = False

            if args.once:
                break

            if not found:
                time.sleep(args.sleep)
            if found and args.post_delay > 0:
                time.sleep(args.post_delay)
    finally:
        session.close()
        logger.info("Worker %s stopped.", args.worker_id)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
