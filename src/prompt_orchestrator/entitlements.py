"""Plan/entitlement helpers for Prompt Orchestrator."""

from __future__ import annotations

import os
from typing import Optional

PLAN_CORE = "core"
PLAN_STUDIO = "studio"
CAPABILITIES = ("visual", "audio", "video", "animation")
_TRUTHY = {"1", "true", "yes", "y", "on"}


def _normalize_plan(plan: Optional[str]) -> str:
    candidate = (plan or "").strip().lower()
    if candidate == PLAN_STUDIO:
        return PLAN_STUDIO
    return PLAN_CORE


def _env_truthy(value: Optional[str]) -> bool:
    if not value:
        return False
    return value.strip().lower() in _TRUTHY


def read_plan_from_env() -> str:
    """Return the current plan from PO_PLAN (defaults to core)."""
    return _normalize_plan(os.getenv("PO_PLAN", PLAN_CORE))


def _allow_video_override() -> bool:
    return _env_truthy(os.getenv("PO_ALLOW_VIDEO"))


def _allow_animation_override() -> bool:
    return _env_truthy(os.getenv("PO_ALLOW_ANIMATION"))


def has_capability(plan: str, capability: str) -> bool:
    normalized_plan = _normalize_plan(plan)
    cap = (capability or "").strip().lower()
    if cap in ("visual", "audio"):
        return True
    if cap == "video":
        return normalized_plan == PLAN_STUDIO or _allow_video_override()
    if cap == "animation":
        return normalized_plan == PLAN_STUDIO or _allow_animation_override()
    return False


def has_capability_video(plan: str) -> bool:
    return has_capability(plan, "video")


def has_capability_animation(plan: str) -> bool:
    return has_capability(plan, "animation")


def snapshot() -> dict:
    plan = read_plan_from_env()
    return {
        "plan": plan,
        "allow_video": _allow_video_override(),
        "allow_animation": _allow_animation_override(),
        "capabilities": {cap: has_capability(plan, cap) for cap in CAPABILITIES},
    }
