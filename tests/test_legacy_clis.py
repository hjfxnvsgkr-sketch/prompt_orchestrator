from __future__ import annotations

from pathlib import Path

import client_cli
import jobs_worker
import requests
import worker_cli


class StubResponse:
    def __init__(self, payload: dict | None = None, status_code: int = 200, text: str = "") -> None:
        self._payload = payload or {}
        self.status_code = status_code
        self.text = text

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise requests.HTTPError(self.text)

    def json(self) -> dict:
        return self._payload


def test_client_cli_single_prompt(monkeypatch) -> None:
    calls: list[tuple[str, dict | None]] = []

    def fake_post(url, json=None, files=None, data=None, timeout=None):  # noqa: ANN001
        calls.append((url, json))
        return StubResponse({"id": "job123", "route": "image_orchestrator"})

    monkeypatch.setattr(client_cli.requests, "post", fake_post)
    exit_code = client_cli.main(["--host", "http://localhost:9999", "Demo prompt"])
    assert exit_code == 0
    assert calls


def test_client_cli_upload_jsonl(monkeypatch, tmp_path: Path) -> None:
    uploads: list[str] = []

    def fake_post(url, json=None, files=None, data=None, timeout=None):  # noqa: ANN001
        uploads.append(url)
        return StubResponse({"jobs_uploaded": 1})

    payload = tmp_path / "payload.jsonl"
    payload.write_text('{"prompt": "Upload me"}\n', encoding="utf-8")
    monkeypatch.setattr(client_cli.requests, "post", fake_post)
    exit_code = client_cli.main(["--host", "http://localhost:9999", "--upload-jsonl", str(payload)])
    assert exit_code == 0
    assert uploads


def test_worker_cli_once(monkeypatch) -> None:
    state = {"claimed": False}

    def fake_get(url, timeout=None):  # noqa: ANN001
        return StubResponse({"status": "ok"})

    def fake_post(url, json=None, files=None, data=None, timeout=None):  # noqa: ANN001
        if url.endswith("/jobs/claim") and not state["claimed"]:
            state["claimed"] = True
            return StubResponse({"id": "job-1", "prompt": "demo prompt"})
        return StubResponse({})

    monkeypatch.setattr(worker_cli.requests, "get", fake_get)
    monkeypatch.setattr(worker_cli.requests, "post", fake_post)
    exit_code = worker_cli.main(["--host", "http://localhost:9999", "--worker-id", "demo", "--once", "--sleep", "0.01"])
    assert exit_code == 0


def test_jobs_worker_dry_run(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("PO_WORKER_LOG", str(tmp_path / "worker.log"))
    events: list[str] = []

    def fake_claim(base_url, worker_id, modalities, routes, session=None):  # noqa: ANN001
        if events:
            return None
        events.append("claimed")
        return {"id": "job-xyz", "prompt": "Image prompt", "modality": "visual", "route": "image_orchestrator"}

    def fake_complete(base_url, worker_id, job_id, result_path, session=None):  # noqa: ANN001
        events.append("complete")

    def fake_fail(base_url, worker_id, job_id, error, session=None):  # noqa: ANN001
        events.append("fail")

    monkeypatch.setattr(jobs_worker, "claim_job", fake_claim)
    monkeypatch.setattr(jobs_worker, "complete_job", fake_complete)
    monkeypatch.setattr(jobs_worker, "fail_job", fake_fail)

    exit_code = jobs_worker.main(
        [
            "--host",
            "http://localhost:8060",
            "--worker-id",
            "mac-worker",
            "--once",
            "--dry-run",
        ]
    )
    assert exit_code == 0
    assert "complete" in events
