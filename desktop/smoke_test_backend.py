"""Lightweight backend smoke test for macOS demo recordings.

Run from repo root:
    python3 desktop/smoke_test_backend.py
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import server  # noqa: E402


def main() -> None:
    temp_dir = tempfile.TemporaryDirectory()
    queue_path = Path(temp_dir.name) / "queue_state.json"
    test_store = server.JobStore(queue_path)
    server.app.dependency_overrides[server.get_store] = lambda: test_store
    try:
        client = TestClient(server.app)

        health_resp = client.get("/health")
        print("GET /health ->", health_resp.status_code, health_resp.json())

        job_payload = {"prompt": "Smoke test prompt", "submitter": "smoke-test"}
        job_resp = client.post("/jobs", json=job_payload)
        job_resp.raise_for_status()
        job_data = job_resp.json()
        print("POST /jobs ->", job_data)

        list_resp = client.get("/jobs")
        list_resp.raise_for_status()
        print("GET /jobs ->", list_resp.json())
    finally:
        server.app.dependency_overrides.pop(server.get_store, None)
        temp_dir.cleanup()


if __name__ == "__main__":
    main()
