"""Studio subscription entitlement helpers (StoreKit-ready, v1-safe)."""

from __future__ import annotations

import os
from typing import Optional

PLAN_CORE = "core"
PLAN_STUDIO = "studio"
CAPABILITIES = ("visual", "audio", "video", "animation")

_TRUTHY = {"1", "true", "yes", "y", "on"}
_FALSY = {"0", "false", "no", "n", "off"}


def _normalize_plan(plan: Optional[str]) -> str:
    candidate = (plan or "").strip().lower()
    if candidate == PLAN_STUDIO:
        return PLAN_STUDIO
    return PLAN_CORE


def _env_override_plan() -> Optional[str]:
    value = os.getenv("PO_STUDIO_ENTITLEMENT")
    if value is None:
        return None
    normalized = value.strip().lower()
    if not normalized:
        return None
    if normalized in _TRUTHY:
        return PLAN_STUDIO
    if normalized in _FALSY:
        return PLAN_CORE
    return None


def _storekit_plan() -> Optional[str]:
    # TODO: integrate StoreKit 2 subscription status (macOS wrapper).
    return None


def get_plan() -> str:
    override = _env_override_plan()
    if override:
        return override
    storekit_plan = _storekit_plan()
    if storekit_plan:
        return _normalize_plan(storekit_plan)
    return PLAN_CORE


def has_capability(capability: str) -> bool:
    cap = (capability or "").strip().lower()
    if cap in ("visual", "audio"):
        return True
    return get_plan() == PLAN_STUDIO


def snapshot() -> dict:
    plan = get_plan()
    return {
        "plan": plan,
        "capabilities": {cap: has_capability(cap) for cap in CAPABILITIES},
    }


def refresh_entitlements() -> dict:
    return snapshot()
