"""Studio subscription entitlement helpers (StoreKit-ready, v1-safe)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Dict, Optional

PLAN_CORE = "core"
PLAN_STUDIO = "studio"
CAPABILITIES = ("visual", "audio", "video", "animation")

_TRUTHY = {"1", "true", "yes", "y", "on"}
_FALSY = {"0", "false", "no", "n", "off"}
_CACHE: Optional[dict] = None


def _normalize_plan(plan: Optional[str]) -> str:
    candidate = (plan or "").strip().lower()
    if candidate == PLAN_STUDIO:
        return PLAN_STUDIO
    return PLAN_CORE


def _env_truthy(value: Optional[str]) -> bool:
    if not value:
        return False
    return value.strip().lower() in _TRUTHY


def _dev_mode_enabled() -> bool:
    return _env_truthy(os.getenv("PO_DEV_MODE"))


def _env_plan() -> Optional[str]:
    value = os.getenv("PO_PLAN")
    if not value:
        return None
    normalized = _normalize_plan(value)
    if normalized in (PLAN_CORE, PLAN_STUDIO):
        return normalized
    return None


def _env_override_plan() -> Optional[str]:
    if not _dev_mode_enabled():
        return None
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


def _resolve_helper_path() -> Optional[Path]:
    root = Path(__file__).resolve().parents[2]
    candidate = root / "desktop" / "storekit_entitlements.swift"
    if candidate.exists():
        return candidate
    return None


def _parse_helper_output(output: str) -> Optional[dict]:
    lines = [line.strip() for line in output.splitlines() if line.strip()]
    for line in reversed(lines):
        try:
            return json.loads(line)
        except json.JSONDecodeError:
            continue
    return None


def _run_storekit_helper() -> dict:
    if sys.platform != "darwin":
        return {"plan": PLAN_CORE, "active": False, "source": "storekit2", "product_id": None, "error": "unsupported_platform"}
    helper = _resolve_helper_path()
    if not helper:
        return {"plan": PLAN_CORE, "active": False, "source": "storekit2", "product_id": None, "error": "helper_missing"}
    cmd = ["/usr/bin/xcrun", "swift", str(helper)]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
    except Exception as exc:  # noqa: BLE001
        return {"plan": PLAN_CORE, "active": False, "source": "storekit2", "product_id": None, "error": str(exc)}
    data = _parse_helper_output(result.stdout or "")
    if not data:
        error = (result.stderr or "").strip() or f"exit_{result.returncode}"
        return {"plan": PLAN_CORE, "active": False, "source": "storekit2", "product_id": None, "error": error}
    plan = _normalize_plan(data.get("plan"))
    active = bool(data.get("active")) or plan == PLAN_STUDIO
    return {
        "plan": plan,
        "active": active,
        "source": data.get("source") or "storekit2",
        "product_id": data.get("product_id"),
        "error": data.get("error"),
    }


def get_plan() -> str:
    override = _env_override_plan()
    if override:
        return override
    if _CACHE and _CACHE.get("plan"):
        return _normalize_plan(_CACHE.get("plan"))
    env_plan = _env_plan()
    if env_plan:
        return env_plan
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
    global _CACHE  # noqa: PLW0603
    override = _env_override_plan()
    if override:
        _CACHE = {
            "plan": override,
            "active": override == PLAN_STUDIO,
            "source": "dev_override",
            "product_id": None,
            "error": None,
        }
        data = _CACHE
    else:
        data = _run_storekit_helper()
        _CACHE = data
    return {
        "plan": _normalize_plan(data.get("plan")),
        "capabilities": {cap: has_capability(cap) for cap in CAPABILITIES},
        "active": bool(data.get("active")),
        "source": data.get("source"),
        "product_id": data.get("product_id"),
        "error": data.get("error"),
    }
