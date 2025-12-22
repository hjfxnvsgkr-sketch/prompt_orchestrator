#!/usr/bin/env python3
"""Sequential worker for Prompt Orchestrator (macOS-friendly).

Pulls jobs via /jobs/claim, dispatches to external AI services based on the
`route` field, then marks the job complete or failed. Designed to run single-
threaded to preserve order and respect external rate limits.
"""

from __future__ import annotations

import argparse
import functools
import logging
import os
import sys
import time
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Optional

import requests
import anyio

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

try:
    from tools.prompt_orchestrator.classifier import normalize_modality, route_for_modality
    from tools.prompt_orchestrator.entitlements import read_plan_from_env, has_capability_animation, has_capability_video
    from tools.prompt_orchestrator.providers import ProviderConfig, generate_stub_audio, render_audio, render_image
except ImportError:
    from classifier import normalize_modality, route_for_modality
    from prompt_orchestrator.entitlements import read_plan_from_env, has_capability_animation, has_capability_video
    from prompt_orchestrator.providers import ProviderConfig, generate_stub_audio, render_audio, render_image

API_TIMEOUT = 60
DEFAULT_SLEEP = 3.0
DEFAULT_OUTPUT_ROOT = Path.home() / "Downloads" / "PromptOrchestrator" / "output"
OUTPUT_ROOT = Path(os.environ.get("PO_OUTPUT_ROOT", DEFAULT_OUTPUT_ROOT))
OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)

DEFAULT_LOG_PATH = Path.home() / "Downloads" / "PromptOrchestrator" / "jobs_worker.log"
LOG_PATH = os.environ.get("PO_WORKER_LOG", str(DEFAULT_LOG_PATH))
Path(LOG_PATH).parent.mkdir(parents=True, exist_ok=True)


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
    parser.add_argument("--debug-provider", action="store_true", help="Log provider errors to stdout for troubleshooting.")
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


def _stub_result(prefix: str) -> str:
    return f"stub-{prefix}-{int(time.time())}"


def send_to_animation_ai(prompt: str, *, dry_run: bool = False) -> str:
    if dry_run:
        return f"dryrun-animation-{int(time.time())}"
    endpoint = os.environ.get("ANIMATION_API_ENDPOINT")
    token = os.environ.get("ANIMATION_API_KEY")
    if not token or not endpoint:
        return _stub_result("animation")
    try:
        data = _post_external(endpoint, token, prompt)
        return str(data.get("id") or data.get("jobId") or data)
    except Exception:
        return _stub_result("animation")


def send_to_video_ai(prompt: str, *, dry_run: bool = False) -> str:
    if dry_run:
        return f"dryrun-video-{int(time.time())}"
    endpoint = os.environ.get("VIDEO_API_ENDPOINT")
    token = os.environ.get("VIDEO_API_KEY")
    if not token or not endpoint:
        return _stub_result("video")
    try:
        data = _post_external(endpoint, token, prompt)
        return str(data.get("id") or data.get("jobId") or data)
    except Exception:
        return _stub_result("video")


def send_to_default_ai(prompt: str, *, dry_run: bool = False) -> str:
    if dry_run:
        return f"dryrun-default-{int(time.time())}"
    endpoint = os.environ.get("DEFAULT_AI_ENDPOINT")
    token = os.environ.get("DEFAULT_AI_KEY")
    if not token or not endpoint:
        return _stub_result("default")
    try:
        data = _post_external(endpoint, token, prompt)
        return str(data.get("id") or data.get("result") or data)
    except Exception:
        return _stub_result("default")


ROUTE_HANDLERS: Dict[str, Callable[..., str]] = {
    "default": send_to_default_ai,
    "video_processing": send_to_video_ai,
    "animation_processing": send_to_animation_ai,
}


def dispatch_prompt(prompt: str, route: str, *, dry_run: bool = False, job_id: Optional[str] = None) -> str:
    handler = ROUTE_HANDLERS.get(route, send_to_default_ai)
    return handler(prompt, dry_run=dry_run)


def _resolve_output_dir(job: Dict[str, object]) -> Path:
    target = job.get("target_dir")
    if target:
        try:
            return Path(str(target))
        except Exception:
            return OUTPUT_ROOT / str(job["id"])
    return OUTPUT_ROOT / str(job["id"])


def _get_env(*keys: str) -> Optional[str]:
    for key in keys:
        value = os.environ.get(key)
        if value and value.strip():
            return value.strip()
    return None


def process_job(
    base_url: str,
    worker_id: str,
    job: Dict[str, object],
    *,
    dry_run: bool,
    session: Optional[requests.Session],
    logger: logging.Logger,
    provider_config: ProviderConfig,
    debug_provider: bool = False,
) -> None:
    job_id = str(job["id"])
    prompt = str(job["prompt"])
    modality = normalize_modality(str(job.get("modality") or "auto"), prompt)
    route = str(job.get("route") or route_for_modality(modality))
    logger.info("Processing job %s (route=%s, modality=%s)", job_id, route, modality)
    target_dir = _resolve_output_dir(job)
    plan = read_plan_from_env()
    if modality == "video" and not has_capability_video(plan):
        fail_job(base_url, worker_id, job_id, "upgrade_required: video", session=session)
        logger.warning("Job %s blocked (video requires Studio plan).", job_id)
        return
    if modality == "animation" and not has_capability_animation(plan):
        fail_job(base_url, worker_id, job_id, "upgrade_required: animation", session=session)
        logger.warning("Job %s blocked (animation requires Studio plan).", job_id)
        return
    try:
        if route == "image_orchestrator":
            result_path = anyio.run(functools.partial(render_image, prompt, job_id, target_dir, dry_run=dry_run))
            result = str(result_path)
        elif route == "audio_processing":
            audio_path = target_dir / "audio.mp3"
            if dry_run:
                generate_stub_audio(prompt, audio_path.with_suffix(".txt"))
                result = str(audio_path.with_suffix(".txt"))
            else:
                result_path = render_audio(prompt, job_id, target_dir, provider_config)
                result = str(result_path)
        else:
            result = dispatch_prompt(prompt, route, dry_run=dry_run, job_id=job_id)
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
    provider_config: ProviderConfig,
    debug_provider: bool,
) -> bool:
    job = claim_job(base_url, worker_id, modalities, routes, session=session)
    if not job:
        return False
    process_job(
        base_url,
        worker_id,
        job,
        dry_run=dry_run,
        session=session,
        logger=logger,
        provider_config=provider_config,
        debug_provider=debug_provider,
    )
    return True


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    logger = setup_logging()
    modalities = _split_csv(args.modalities)
    routes = _split_csv(args.routes)
    base_url = args.host.rstrip("/")

    session = requests.Session()
    provider_config = ProviderConfig(
        audio_api_key=os.environ.get("AUDIO_API_KEY"),
        audio_endpoint=_get_env("AUDIO_API_ENDPOINT", "AUDIO_ENDPOINT", "DEFAULT_AUDIO_ENDPOINT"),
    )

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
                    provider_config=provider_config,
                    debug_provider=args.debug_provider,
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
