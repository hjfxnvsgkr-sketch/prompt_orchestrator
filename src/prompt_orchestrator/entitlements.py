"""Plan/entitlement helpers for Prompt Orchestrator (v2-studio)."""

from __future__ import annotations

from . import studio_entitlements as studio

PLAN_CORE = studio.PLAN_CORE
PLAN_STUDIO = studio.PLAN_STUDIO
CAPABILITIES = studio.CAPABILITIES


def read_plan_from_env() -> str:
    """Return the current plan (StoreKit-ready; defaults to core)."""
    return studio.get_plan()


def has_capability(plan: str, capability: str) -> bool:
    _ = plan
    return studio.has_capability(capability)


def has_capability_video(plan: str) -> bool:
    return has_capability(plan, "video")


def has_capability_animation(plan: str) -> bool:
    return has_capability(plan, "animation")


def snapshot() -> dict:
    plan = read_plan_from_env()
    return {
        "plan": plan,
        "allow_video": plan == PLAN_STUDIO,
        "allow_animation": plan == PLAN_STUDIO,
        "capabilities": {cap: has_capability(plan, cap) for cap in CAPABILITIES},
    }


def refresh_entitlements() -> dict:
    return studio.refresh_entitlements()
