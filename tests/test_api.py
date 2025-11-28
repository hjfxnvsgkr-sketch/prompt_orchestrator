from __future__ import annotations

import sys
import time
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import prompt_orchestrator.server as server  # type: ignore  # noqa: E402
from prompt_orchestrator.jobs import JobQueue, ManifestWriter  # type: ignore  # noqa: E402
from prompt_orchestrator.pipeline import PromptPipeline  # type: ignore  # noqa: E402
from prompt_orchestrator.presets import PresetStore  # type: ignore  # noqa: E402


def test_fastapi_jobs_endpoint(tmp_path: Path) -> None:
    queue = JobQueue(tmp_path / "queue.json")
    pipeline = PromptPipeline(PresetStore(), output_root=tmp_path / "output", log_path=tmp_path / "pipeline.log")
    manifest = ManifestWriter(tmp_path / "manifests")

    server.app.dependency_overrides[server.get_queue] = lambda: queue
    server.app.dependency_overrides[server.get_pipeline] = lambda: pipeline
    server.app.dependency_overrides[server.get_manifest] = lambda: manifest

    client = TestClient(server.app)
    try:
        resp = client.post("/jobs", json={"prompt": "Looping ambience audio for tavern"})
        resp.raise_for_status()
        job = resp.json()
        assert job["id"]
        assert job["route"] == "audio_processing"

        # Background task processes immediately; allow a short grace period.
        deadline = time.time() + 5
        while time.time() < deadline:
            state = queue.get(job["id"])
            if state.status.name == "completed":
                break
            time.sleep(0.1)

        completed = queue.get(job["id"])
        assert completed.status.name == "completed"
        assert manifest.json_path.exists()
    finally:
        server.app.dependency_overrides = {}
