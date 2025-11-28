#!/usr/bin/env python3
"""Self-test for prompt classification and batch submission (Windows pipeline)."""

from __future__ import annotations

import shutil
import tempfile
import sys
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


def make_client() -> tuple[TestClient, Path]:
    tmp_dir = Path(tempfile.mkdtemp(prefix="prompt_orchestrator_test_"))
    queue = JobQueue(tmp_dir / "queue_state.json")
    pipeline = PromptPipeline(PresetStore(), output_root=tmp_dir / "output", log_path=tmp_dir / "pipeline.log")
    manifest = ManifestWriter(tmp_dir / "manifests")
    server.app.dependency_overrides[server.get_queue] = lambda: queue
    server.app.dependency_overrides[server.get_pipeline] = lambda: pipeline
    server.app.dependency_overrides[server.get_manifest] = lambda: manifest
    return TestClient(server.app), tmp_dir


def main() -> int:
    client, tmp_dir = make_client()
    try:
        single_payload = {"prompt": "High-res image sprite of a knight on horseback"}
        resp_single = client.post("/jobs", json=single_payload)
        resp_single.raise_for_status()
        single = resp_single.json()
        assert single["modality"] == "visual", f"Expected visual, got {single['modality']}"
        print(f"Single prompt classified as {single['modality']} with route {single['route']} (id {single['id']})")

        list_payload = ["Sprite sheet for the hero", "Looping audio sfx for rain"]
        resp_list = client.post("/jobs", json=list_payload)
        resp_list.raise_for_status()
        list_jobs = resp_list.json()
        list_entries = list_jobs["jobs"] if "jobs" in list_jobs else [list_jobs]
        assert len(list_entries) == 2, f"Expected 2 jobs, got {len(list_entries)}"
        list_modalities = ", ".join(entry["modality"] for entry in list_entries)
        print(f"List submission modalities: {list_modalities}")

        batch_payload = {
            "prompt": "Texture atlas for a sci-fi corridor\nDesign layered audio sfx for footsteps",
            "submitter": "self-test",
        }
        resp_batch = client.post("/jobs", json=batch_payload)
        resp_batch.raise_for_status()
        batch = resp_batch.json()
        job_entries = batch["jobs"] if "jobs" in batch else [batch]
        modalities = [entry["modality"] for entry in job_entries]
        assert "visual" in modalities, f"Visual job missing in batch: {modalities}"
        assert "audio" in modalities, f"Audio job missing in batch: {modalities}"
        print("Batch submission produced modalities:", ", ".join(modalities))

        listing = client.get("/jobs").json()
        jobs = listing.get("jobs", [])
        print(f"Queued jobs: {len(jobs)} (processing runs in background tasks)")
        print("Pipeline log stored under", tmp_dir / "pipeline.log")
        print("Manifest written to", tmp_dir / "manifests")
        return 0
    finally:
        server.app.dependency_overrides = {}
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
