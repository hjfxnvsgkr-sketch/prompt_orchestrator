from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from prompt_orchestrator import entitlements  # type: ignore  # noqa: E402


def test_default_core_plan(monkeypatch) -> None:
    monkeypatch.delenv("PO_PLAN", raising=False)
    monkeypatch.delenv("PO_ALLOW_VIDEO", raising=False)
    monkeypatch.delenv("PO_ALLOW_ANIMATION", raising=False)
    plan = entitlements.read_plan_from_env()
    assert plan == "core"
    assert entitlements.has_capability(plan, "visual")
    assert entitlements.has_capability(plan, "audio")
    assert not entitlements.has_capability(plan, "video")
    assert not entitlements.has_capability(plan, "animation")


def test_video_override_on_core_is_ignored(monkeypatch) -> None:
    monkeypatch.setenv("PO_PLAN", "core")
    monkeypatch.setenv("PO_ALLOW_VIDEO", "1")
    monkeypatch.delenv("PO_ALLOW_ANIMATION", raising=False)
    plan = entitlements.read_plan_from_env()
    assert not entitlements.has_capability_video(plan)
    assert not entitlements.has_capability_animation(plan)


def test_studio_plan_allows_everything(monkeypatch) -> None:
    monkeypatch.setenv("PO_PLAN", "studio")
    monkeypatch.delenv("PO_ALLOW_VIDEO", raising=False)
    monkeypatch.delenv("PO_ALLOW_ANIMATION", raising=False)
    plan = entitlements.read_plan_from_env()
    assert entitlements.has_capability(plan, "visual")
    assert entitlements.has_capability(plan, "audio")
    assert entitlements.has_capability(plan, "video")
    assert entitlements.has_capability(plan, "animation")


def test_unknown_plan_defaults_to_core(monkeypatch) -> None:
    monkeypatch.setenv("PO_PLAN", "enterprise")
    monkeypatch.delenv("PO_ALLOW_VIDEO", raising=False)
    monkeypatch.delenv("PO_ALLOW_ANIMATION", raising=False)
    plan = entitlements.read_plan_from_env()
    assert plan == "core"
