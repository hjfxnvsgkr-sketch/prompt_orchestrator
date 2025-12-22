from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from prompt_orchestrator import entitlements  # type: ignore  # noqa: E402


def test_default_core_plan(monkeypatch) -> None:
    monkeypatch.setattr(entitlements.studio, "_CACHE", None)
    monkeypatch.delenv("PO_DEV_MODE", raising=False)
    monkeypatch.delenv("PO_STUDIO_ENTITLEMENT", raising=False)
    plan = entitlements.read_plan_from_env()
    assert plan == "core"
    assert entitlements.has_capability(plan, "visual")
    assert entitlements.has_capability(plan, "audio")
    assert not entitlements.has_capability(plan, "video")
    assert not entitlements.has_capability(plan, "animation")


def test_forced_studio_plan(monkeypatch) -> None:
    monkeypatch.setattr(entitlements.studio, "_CACHE", None)
    monkeypatch.setenv("PO_DEV_MODE", "1")
    monkeypatch.setenv("PO_STUDIO_ENTITLEMENT", "1")
    plan = entitlements.read_plan_from_env()
    assert plan == "studio"
    assert entitlements.has_capability_video(plan)
    assert entitlements.has_capability_animation(plan)


def test_forced_core_plan(monkeypatch) -> None:
    monkeypatch.setattr(entitlements.studio, "_CACHE", None)
    monkeypatch.setenv("PO_DEV_MODE", "1")
    monkeypatch.setenv("PO_STUDIO_ENTITLEMENT", "0")
    plan = entitlements.read_plan_from_env()
    assert plan == "core"
    assert not entitlements.has_capability(plan, "video")
    assert not entitlements.has_capability(plan, "animation")


def test_unknown_plan_defaults_to_core(monkeypatch) -> None:
    monkeypatch.setattr(entitlements.studio, "_CACHE", None)
    monkeypatch.setenv("PO_DEV_MODE", "1")
    monkeypatch.setenv("PO_STUDIO_ENTITLEMENT", "enterprise")
    plan = entitlements.read_plan_from_env()
    assert plan == "core"
