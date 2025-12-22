from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from prompt_orchestrator import studio_entitlements  # type: ignore  # noqa: E402


class DummyResult:
    def __init__(self, stdout: str, stderr: str = "", returncode: int = 0) -> None:
        self.stdout = stdout
        self.stderr = stderr
        self.returncode = returncode


def test_refresh_entitlements_uses_helper_output(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setattr(studio_entitlements, "_CACHE", None)
    monkeypatch.delenv("PO_DEV_MODE", raising=False)
    monkeypatch.delenv("PO_STUDIO_ENTITLEMENT", raising=False)
    monkeypatch.setattr(studio_entitlements.sys, "platform", "darwin")

    helper_path = tmp_path / "storekit_entitlements.swift"
    helper_path.write_text("// stub helper")
    monkeypatch.setattr(studio_entitlements, "_resolve_helper_path", lambda: helper_path)

    payload = {
        "plan": "studio",
        "active": True,
        "source": "storekit2",
        "product_id": "com.example.studio",
        "error": None,
    }
    stdout = json.dumps(payload)

    def fake_run(*args, **kwargs):
        return DummyResult(stdout=stdout, stderr="", returncode=0)

    monkeypatch.setattr(studio_entitlements.subprocess, "run", fake_run)

    data = studio_entitlements.refresh_entitlements()
    assert data["plan"] == "studio"
    assert data["active"] is True
    assert data["capabilities"]["video"] is True
    assert data["capabilities"]["animation"] is True


def test_refresh_entitlements_handles_bad_output(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setattr(studio_entitlements, "_CACHE", None)
    monkeypatch.delenv("PO_DEV_MODE", raising=False)
    monkeypatch.delenv("PO_STUDIO_ENTITLEMENT", raising=False)
    monkeypatch.setattr(studio_entitlements.sys, "platform", "darwin")

    helper_path = tmp_path / "storekit_entitlements.swift"
    helper_path.write_text("// stub helper")
    monkeypatch.setattr(studio_entitlements, "_resolve_helper_path", lambda: helper_path)

    def fake_run(*args, **kwargs):
        return DummyResult(stdout="", stderr="boom", returncode=1)

    monkeypatch.setattr(studio_entitlements.subprocess, "run", fake_run)

    data = studio_entitlements.refresh_entitlements()
    assert data["plan"] == "core"
    assert data["error"] in {"boom", "exit_1"}
