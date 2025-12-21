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
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import server  # noqa: E402
from prompt_orchestrator.jobs import JobQueue  # type: ignore  # noqa: E402
from prompt_orchestrator.pipeline import PromptPipeline  # type: ignore  # noqa: E402
from prompt_orchestrator.presets import PresetStore  # type: ignore  # noqa: E402


def main() -> None:
    temp_dir = tempfile.TemporaryDirectory()
    queue_path = Path(temp_dir.name) / "queue_state.json"
    test_store = server.JobStore(queue_path)
    server.app.dependency_overrides[server.get_store] = lambda: test_store
    try:
        client = TestClient(server.app)

        health_resp = client.get("/health")
        print("GET /health ->", health_resp.status_code, health_resp.json())

        job_payloads = [
            {"prompt": "Smoke test visual", "modality": "visual", "submitter": "smoke-test"},
            {"prompt": "Smoke test audio", "modality": "audio", "submitter": "smoke-test"},
        ]
        for payload in job_payloads:
            job_resp = client.post("/jobs", json=payload)
            job_resp.raise_for_status()
            job_data = job_resp.json()
            print("POST /jobs ->", job_data)

        list_resp = client.get("/jobs")
        list_resp.raise_for_status()
        print("GET /jobs ->", list_resp.json())

        # Pipeline smoke (stub by default; set PO_REAL_PROVIDERS=1 with real keys to hit providers)
        queue = JobQueue(Path(temp_dir.name) / "pipeline_queue.json")
        pipeline = PromptPipeline(
            PresetStore(),
            output_root=Path(temp_dir.name) / "output",
            log_path=Path(temp_dir.name) / "pipeline.log",
        )
        visual_job = queue.enqueue("Smoke test visual", modality="visual", preset="visual", submitter="smoke-test")
        visual_result = pipeline.process(visual_job, preset_name=visual_job.preset)
        print("Pipeline visual output ->", visual_result.output_path)

        audio_job = queue.enqueue("Smoke test audio", modality="audio", preset="audio", submitter="smoke-test")
        audio_result = pipeline.process(audio_job, preset_name=audio_job.preset)
        print("Pipeline audio output ->", audio_result.output_path)
    finally:
        server.app.dependency_overrides.pop(server.get_store, None)
        temp_dir.cleanup()


if __name__ == "__main__":
    main()
