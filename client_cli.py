#!/usr/bin/env python3
"""Submit prompts to the Prompt Orchestrator."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Iterable, Optional

import requests


def _upgrade_message(resp: requests.Response) -> Optional[str]:
    if resp.status_code not in (400, 403):
        return None
    feature = None
    detail = None
    try:
        payload = resp.json()
        if isinstance(payload, dict):
            if payload.get("error") == "upgrade_required":
                feature = payload.get("feature") or "video/animation"
            detail = payload.get("detail") or payload.get("code") or payload.get("error")
            if isinstance(detail, dict) and detail.get("error") == "upgrade_required":
                feature = detail.get("feature") or "video/animation"
        else:
            detail = payload
    except ValueError:
        detail = resp.text
    if not feature and isinstance(detail, str) and "upgrade_required" in detail:
        feature = detail.split(":", 1)[-1].strip() if ":" in detail else "video/animation"
    if feature:
        return f"Plan does not allow {feature}; requires Studio plan."
    return None


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Submit prompts to the orchestrator.", formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument("--host", default="http://localhost:8060", help="Orchestrator base URL.")
    parser.add_argument("--submitter", "-s", default="unknown", help="Your identifier.")
    parser.add_argument("--target-dir", help="Optional target output directory hint.")
    parser.add_argument("--modality", choices=("audio", "visual", "animation", "video"), help="Override modality.")
    parser.add_argument("--payload", help="Extra JSON payload per job.")
    parser.add_argument("--from-file", type=Path, help="Read prompts from file (one per line or JSONL).")
    parser.add_argument("--upload-jsonl", type=Path, help="Upload raw JSON/JSONL through the batch endpoint.")
    parser.add_argument("prompt", nargs="*", help="Prompt text (if omitted, read from stdin).")
    return parser.parse_args(argv)


def iter_prompts(args: argparse.Namespace) -> Iterable[str]:
    if args.from_file:
        path = args.from_file
        if not path.exists():
            raise FileNotFoundError(path)
        if path.suffix.lower() in {".jsonl", ".json"}:
            with path.open("r", encoding="utf-8") as handle:
                for line in handle:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        payload = json.loads(line)
                        text = payload.get("prompt")
                        if text:
                            yield text
                    except json.JSONDecodeError:
                        continue
        else:
            with path.open("r", encoding="utf-8") as handle:
                for line in handle:
                    text = line.strip()
                    if text:
                        yield text
        return

    if args.prompt:
        yield " ".join(args.prompt)
        return

    stdin_text = sys.stdin.read().strip()
    if stdin_text:
        yield stdin_text


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    base = args.host.rstrip("/")
    payload_extra = {}
    if args.payload:
        payload_extra = json.loads(args.payload)

    if args.upload_jsonl:
        path = args.upload_jsonl
        if not path.exists():
            print(f"File not found: {path}", file=sys.stderr)
            return 1
        with path.open("rb") as handle:
            files = {"file": (path.name, handle, "application/json")}
            data = {"default_submitter": args.submitter}
            resp = requests.post(f"{base}/jobs/upload", files=files, data=data, timeout=30)
        try:
            resp.raise_for_status()
        except requests.HTTPError as exc:
            print(f"Failed to upload JSONL: {exc} -> {resp.text}", file=sys.stderr)
            return 2
        data = resp.json()
        print(json.dumps(data, indent=2))
        return 0

    has_prompt = False
    for prompt in iter_prompts(args):
        has_prompt = True
        payload = {
            "prompt": prompt,
            "modality": args.modality,
            "submitter": args.submitter,
            "target_dir": args.target_dir,
            "payload": payload_extra,
        }
        resp = requests.post(f"{base}/jobs", json=payload, timeout=10)
        upgrade = _upgrade_message(resp)
        if upgrade:
            print(upgrade, file=sys.stderr)
            return 2
        try:
            resp.raise_for_status()
        except requests.HTTPError as exc:
            print(f"Failed to submit prompt: {exc} -> {resp.text}", file=sys.stderr)
            return 2
        data = resp.json()
        print(json.dumps(data, indent=2))
    if not has_prompt:
        print("No prompts provided.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
