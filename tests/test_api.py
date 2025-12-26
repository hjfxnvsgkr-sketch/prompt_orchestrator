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


def test_claim_complete_fail_flow(tmp_path: Path, monkeypatch) -> None:
    # Force worker mode so jobs stay queued until claimed.
    monkeypatch.setenv("PO_PROCESS_MODE", "worker")
    queue = JobQueue(tmp_path / "queue.json")
    pipeline = PromptPipeline(PresetStore(), output_root=tmp_path / "output", log_path=tmp_path / "pipeline.log")
    manifest = ManifestWriter(tmp_path / "manifests")

    server.app.dependency_overrides[server.get_queue] = lambda: queue
    server.app.dependency_overrides[server.get_pipeline] = lambda: pipeline
    server.app.dependency_overrides[server.get_manifest] = lambda: manifest

    client = TestClient(server.app)
    try:
        # Enqueue a job
        resp = client.post("/jobs", json={"prompt": "Test image", "submitter": "pytest"})
        resp.raise_for_status()
        job = resp.json()
        job_id = job["id"]

        # Claim it
        claim = client.post("/jobs/claim", json={"worker_id": "test-worker", "modalities": ["visual"]})
        claim.raise_for_status()
        claimed = claim.json()
        assert claimed["id"] == job_id
        assert claimed["status"] == "in_progress"

        # Complete it
        done = client.post(f"/jobs/{job_id}/complete", json={"worker_id": "test-worker", "result_path": "samples/output/test.png"})
        done.raise_for_status()
        completed = done.json()
        assert completed["status"] == "completed"
        assert completed["result_path"] == "samples/output/test.png"

        # Fail flow
        fail_resp = client.post("/jobs", json={"prompt": "Test audio", "modality": "audio"})
        fail_resp.raise_for_status()
        fail_job = fail_resp.json()
        fail_id = fail_job["id"]
        claim2 = client.post("/jobs/claim", json={"worker_id": "test-worker", "modalities": ["audio"]})
        claim2.raise_for_status()
        client.post(f"/jobs/{fail_id}/fail", json={"worker_id": "test-worker", "error": "boom"}).raise_for_status()
        failed = client.get(f"/jobs/{fail_id}").json()
        assert failed["status"] == "failed"
        assert failed["error"] == "boom"
    finally:
        server.app.dependency_overrides = {}


def test_auto_modality_is_normalized(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("PO_PROCESS_MODE", "worker")
    queue = JobQueue(tmp_path / "queue.json")
    pipeline = PromptPipeline(PresetStore(), output_root=tmp_path / "output", log_path=tmp_path / "pipeline.log")
    manifest = ManifestWriter(tmp_path / "manifests")

    server.app.dependency_overrides[server.get_queue] = lambda: queue
    server.app.dependency_overrides[server.get_pipeline] = lambda: pipeline
    server.app.dependency_overrides[server.get_manifest] = lambda: manifest

    client = TestClient(server.app)
    try:
        visual_resp = client.post("/jobs", json={"prompt": "High-res concept art of a robot", "modality": "auto"})
        visual_resp.raise_for_status()
        visual_job = visual_resp.json()
        assert visual_job["modality"] == "visual"
        assert queue.get(visual_job["id"]).modality == "visual"

        audio_resp = client.post("/jobs", json={"prompt": "Friendly voiceover for kids' app", "modality": "auto"})
        audio_resp.raise_for_status()
        audio_job = audio_resp.json()
        assert audio_job["modality"] == "audio"
        assert queue.get(audio_job["id"]).modality == "audio"
    finally:
        server.app.dependency_overrides = {}


def test_video_modality_requires_entitlement(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("PO_PROCESS_MODE", "worker")
    monkeypatch.setenv("PO_PLAN", "core")
    queue = JobQueue(tmp_path / "queue.json")
    pipeline = PromptPipeline(PresetStore(), output_root=tmp_path / "output", log_path=tmp_path / "pipeline.log")
    manifest = ManifestWriter(tmp_path / "manifests")

    server.app.dependency_overrides[server.get_queue] = lambda: queue
    server.app.dependency_overrides[server.get_pipeline] = lambda: pipeline
    server.app.dependency_overrides[server.get_manifest] = lambda: manifest

    client = TestClient(server.app)
    try:
        visual = client.post("/jobs", json={"prompt": "Test visual", "modality": "visual"})
        visual.raise_for_status()
        audio = client.post("/jobs", json={"prompt": "Test audio", "modality": "audio"})
        audio.raise_for_status()
        baseline_count = len(queue.list())

        blocked = client.post("/jobs", json={"prompt": "Test video", "modality": "video"})
        assert blocked.status_code == 403
        assert blocked.json() == {"error": "upgrade_required", "feature": "video"}
        assert len(queue.list()) == baseline_count

        blocked_anim = client.post("/jobs", json={"prompt": "Test animation", "modality": "animation"})
        assert blocked_anim.status_code == 403
        assert blocked_anim.json() == {"error": "upgrade_required", "feature": "animation"}
        assert len(queue.list()) == baseline_count
    finally:
        server.app.dependency_overrides = {}


def test_video_animation_allowed_in_studio_plan(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("PO_PROCESS_MODE", "worker")
    monkeypatch.setenv("PO_PLAN", "studio")
    queue = JobQueue(tmp_path / "queue.json")
    pipeline = PromptPipeline(PresetStore(), output_root=tmp_path / "output", log_path=tmp_path / "pipeline.log")
    manifest = ManifestWriter(tmp_path / "manifests")

    server.app.dependency_overrides[server.get_queue] = lambda: queue
    server.app.dependency_overrides[server.get_pipeline] = lambda: pipeline
    server.app.dependency_overrides[server.get_manifest] = lambda: manifest

    client = TestClient(server.app)
    try:
        video = client.post("/jobs", json={"prompt": "Test video", "modality": "video"})
        video.raise_for_status()
        assert video.json()["modality"] == "video"

        animation = client.post("/jobs", json={"prompt": "Test animation", "modality": "animation"})
        animation.raise_for_status()
        assert animation.json()["modality"] == "animation"
    finally:
        server.app.dependency_overrides = {}


def test_studio_refresh_endpoint_ok(monkeypatch) -> None:
    payload = {
        "ok": True,
        "message": "Studio subscription active.",
        "plan": "studio",
        "active_product_ids": [server.studio_entitlements.STUDIO_MONTHLY],
        "checked_product_ids": [
            server.studio_entitlements.STUDIO_MONTHLY,
            server.studio_entitlements.STUDIO_YEARLY,
        ],
        "ts_utc": "2025-01-01T00:00:00Z",
        "source": "storekit",
    }
    monkeypatch.setattr(server.studio_entitlements, "run_storekit_action", lambda action, product_id=None: payload)
    client = TestClient(server.app)
    resp = client.post("/studio/refresh-entitlements")
    resp.raise_for_status()
    assert resp.json() == payload


def test_studio_purchase_missing_helper(monkeypatch) -> None:
    payload = {
        "ok": False,
        "message": "StoreKit helper not available.",
        "plan": "core",
        "active_product_ids": [],
        "checked_product_ids": [
            server.studio_entitlements.STUDIO_MONTHLY,
            server.studio_entitlements.STUDIO_YEARLY,
        ],
        "ts_utc": "2025-01-01T00:00:00Z",
        "source": "stub",
    }
    monkeypatch.setattr(server.studio_entitlements, "run_storekit_action", lambda action, product_id=None: payload)
    client = TestClient(server.app)
    resp = client.post("/studio/purchase", json={"product_id": server.studio_entitlements.STUDIO_MONTHLY})
    resp.raise_for_status()
    assert resp.json() == payload


def test_studio_restore_handles_exception(monkeypatch) -> None:
    def boom(*args, **kwargs):
        raise RuntimeError("boom")

    monkeypatch.setattr(server.studio_entitlements, "run_storekit_action", boom)
    client = TestClient(server.app)
    resp = client.post("/studio/restore")
    resp.raise_for_status()
    payload = resp.json()
    assert payload["ok"] is False
    assert payload["source"] == "stub"
