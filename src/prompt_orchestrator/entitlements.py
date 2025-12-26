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
    data = studio.snapshot()
    plan = data.get("plan", PLAN_CORE)
    return {
        "plan": plan,
        "allow_video": plan == PLAN_STUDIO,
        "allow_animation": plan == PLAN_STUDIO,
        "capabilities": data.get("capabilities") or {cap: has_capability(plan, cap) for cap in CAPABILITIES},
        "checked_product_ids": data.get("checked_product_ids", []),
        "active_product_ids": data.get("active_product_ids", []),
        "ts_utc": data.get("ts_utc", ""),
        "source": data.get("source"),
    }


def refresh_entitlements() -> dict:
    return studio.refresh_entitlements()


def run_storekit_action(action: str, product_id: str | None = None) -> dict:
    return studio.run_storekit_action(action, product_id=product_id)
