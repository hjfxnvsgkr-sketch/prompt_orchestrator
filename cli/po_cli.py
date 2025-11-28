#!/usr/bin/env python3
"""
Prompt Orchestrator - Minimal CLI

Requirements:
    - Python 3.11
    - requests (pip install requests)

Config (environment variables):
    PO_BACKEND_URL  -> base URL of the orchestrator backend (e.g. https://po-api.example.com)
    PO_API_KEY      -> optional bearer/API key for the backend
"""

import os
import sys
import argparse
import json
from typing import Any, Dict

import requests

# Gerçek API route'un ne ise burayı ona göre güncelleyebilirsin.
ORCHESTRATE_PATH = "/v1/orchestrate"


class ConfigError(RuntimeError):
    """Config ile ilgili bir problem olduğunda fırlatılır."""
    pass


def get_config() -> tuple[str, str | None]:
    """Gerekli ortam değişkenlerini okur."""
    base_url = os.environ.get("PO_BACKEND_URL")
    api_key = os.environ.get("PO_API_KEY")

    if not base_url:
        raise ConfigError(
            "PO_BACKEND_URL is not set. "
            "Set it to your orchestrator backend URL, e.g. https://po-api.example.com"
        )

    return base_url.rstrip("/"), api_key


def call_backend(endpoint: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Backend'e HTTP POST isteği atar."""
    base_url, api_key = get_config()
    url = f"{base_url}{endpoint}"

    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    response = requests.post(url, headers=headers, json=payload, timeout=60)
    response.raise_for_status()

    try:
        return response.json()
    except ValueError as exc:
        raise RuntimeError(f"Backend returned non-JSON response from {url}") from exc


def cmd_run(args: argparse.Namespace) -> int:
    """`run` komutu: tek prompt gönderir."""
    payload: Dict[str, Any] = {
        "prompt": args.prompt,
        "model": args.model,
    }

    try:
        result = call_backend(ORCHESTRATE_PATH, payload)
    except (ConfigError, requests.RequestException, RuntimeError) as exc:
        print(f"[CLI] Error: {exc}", file=sys.stderr)
        return 1

    output = result.get("output")
    if output is not None:
        print(output)
    else:
        print(json.dumps(result, indent=2, ensure_ascii=False))

    return 0


def build_parser() -> argparse.ArgumentParser:
    """Argüman yorumlayıcıyı kurar."""
    parser = argparse.ArgumentParser(
        prog="prompt-orchestrator",
        description="CLI client for Prompt Orchestrator backend.",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # run: tek prompt gönder
    run_parser = subparsers.add_parser("run", help="Send a single prompt.")
    run_parser.add_argument("prompt", help="Prompt text (wrap in quotes).")
    run_parser.add_argument(
        "--model",
        default="default",
        help="Model or route name to use (default: %(default)s).",
    )
    run_parser.set_defaults(func=cmd_run)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    func = getattr(args, "func", None)
    if func is None:
        parser.print_help()
        return 1
    return func(args)


if __name__ == "__main__":
    raise SystemExit(main())