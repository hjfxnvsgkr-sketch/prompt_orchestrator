from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from prompt_orchestrator import studio_entitlements  # type: ignore  # noqa: E402


def test_default_core_plan(monkeypatch) -> None:
    monkeypatch.setattr(studio_entitlements, "_CACHE", None)
    monkeypatch.delenv("PO_DEV_MODE", raising=False)
    monkeypatch.delenv("PO_STUDIO_ENTITLEMENT", raising=False)
    assert studio_entitlements.get_plan() == "core"
    assert studio_entitlements.has_capability("visual")
    assert studio_entitlements.has_capability("audio")
    assert not studio_entitlements.has_capability("video")
    assert not studio_entitlements.has_capability("animation")


def test_forced_studio_plan(monkeypatch) -> None:
    monkeypatch.setattr(studio_entitlements, "_CACHE", None)
    monkeypatch.setenv("PO_DEV_MODE", "1")
    monkeypatch.setenv("PO_STUDIO_ENTITLEMENT", "1")
    assert studio_entitlements.get_plan() == "studio"
    assert studio_entitlements.has_capability("video")
    assert studio_entitlements.has_capability("animation")


def test_forced_core_plan(monkeypatch) -> None:
    monkeypatch.setattr(studio_entitlements, "_CACHE", None)
    monkeypatch.setenv("PO_DEV_MODE", "1")
    monkeypatch.setenv("PO_STUDIO_ENTITLEMENT", "0")
    assert studio_entitlements.get_plan() == "core"
    assert not studio_entitlements.has_capability("video")
    assert not studio_entitlements.has_capability("animation")


def test_override_requires_dev_mode(monkeypatch) -> None:
    monkeypatch.setattr(studio_entitlements, "_CACHE", None)
    monkeypatch.delenv("PO_DEV_MODE", raising=False)
    monkeypatch.setenv("PO_STUDIO_ENTITLEMENT", "1")
    assert studio_entitlements.get_plan() == "core"
