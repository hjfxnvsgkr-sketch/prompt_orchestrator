#!/usr/bin/env python3
"""Dry-run worker smoke test.

Requires a running Prompt Orchestrator server on PO_HOST (default http://localhost:8060).
Seeds a few prompts, then processes them once with the worker in dry-run mode.
"""

from __future__ import annotations

import os
import time
from typing import List

import requests

from jobs_worker import poll_once, setup_logging


def seed_prompts(base_url: str, prompts: List[str]) -> List[str]:
    payload = {"prompt": "\n".join(prompts), "submitter": "worker-selftest"}
    resp = requests.post(f"{base_url}/jobs", json=payload, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    if isinstance(data, dict):
        if "job_ids" in data:
            return list(data["job_ids"])
        if "id" in data:
            return [data["id"]]
    return []


def main() -> int:
    base_url = os.getenv("PO_HOST", "http://localhost:8060").rstrip("/")
    prompts = [
        "Image: cinematic render of a neon skyline",
        "Audio: design crisp UI click sfx",
        "Texture map for a medieval shield",
    ]
    logger = setup_logging()
    try:
        job_ids = seed_prompts(base_url, prompts)
    except Exception as exc:  # noqa: BLE001
        print(f"Failed to seed test jobs: {exc}")
        return 1

    session = requests.Session()
    processed = 0
    try:
        for _ in range(len(prompts)):
            found = poll_once(
                base_url,
                worker_id="dry-run-worker",
                modalities=None,
                routes=None,
                dry_run=True,
                session=session,
                logger=logger,
            )
            if not found:
                break
            processed += 1
            time.sleep(0.2)
    finally:
        session.close()

    print(f"Seeded {len(job_ids)} jobs, processed {processed} in dry-run mode.")
    return 0 if processed else 1


if __name__ == "__main__":
    raise SystemExit(main())
