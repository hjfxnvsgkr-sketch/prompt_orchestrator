#!/usr/bin/env python3
"""Basic worker loop for the Prompt Orchestrator."""

from __future__ import annotations

import argparse
import json
import sys
import time
from typing import Iterable, Optional

import requests


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Claim jobs from the orchestrator.", formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument("--host", default="http://localhost:8060", help="Orchestrator base URL.")
    parser.add_argument("--worker-id", "-w", required=True, help="Unique worker identifier.")
    parser.add_argument(
        "--modalities",
        help="Comma-separated modalities to process (default all).",
    )
    parser.add_argument("--once", action="store_true", help="Claim at most one job.")
    parser.add_argument("--sleep", type=float, default=5.0, help="Delay between polls when no jobs (seconds).")
    return parser.parse_args(argv)


def get_json(base: str, endpoint: str) -> dict:
    resp = requests.get(f"{base}{endpoint}", timeout=10)
    resp.raise_for_status()
    return resp.json()


def post_json(base: str, endpoint: str, payload: dict) -> dict:
    resp = requests.post(f"{base}{endpoint}", json=payload, timeout=10)
    resp.raise_for_status()
    if resp.text:
        return resp.json()
    return {}


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    base = args.host.rstrip("/")
    modalities = None
    if args.modalities:
        modalities = [m.strip() for m in args.modalities.split(",") if m.strip()]

    try:
        health = get_json(base, "/health")
        if health.get("status") != "ok":
            print(f"Warning: orchestrator health check returned {health}", file=sys.stderr)
    except Exception as exc:
        print(f"Failed to contact orchestrator: {exc}", file=sys.stderr)
        return 1

    while True:
        try:
            payload = {
                "worker_id": args.worker_id,
                "modalities": modalities,
            }
            job = post_json(base, "/jobs/claim", payload)
        except requests.HTTPError as exc:
            print(f"Claim failed: {exc}", file=sys.stderr)
            time.sleep(args.sleep)
            continue
        if not job:
            print("No jobs available; sleeping.")
            time.sleep(args.sleep)
            if args.once:
                break
            continue

        print("Claimed job:")
        print(json.dumps(job, indent=2))

        job_id = job["id"]
        print("Marking job failed (manual loop) – edit worker_cli to integrate pipelines.")
        try:
            post_json(
                base,
                f"/jobs/{job_id}/fail",
                {"worker_id": args.worker_id, "error": "manual worker_cli placeholder"},
            )
        except requests.HTTPError as exc:
            print(f"Failed to mark job failed: {exc}", file=sys.stderr)

        if args.once:
            break

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
