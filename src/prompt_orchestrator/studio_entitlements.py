"""Studio subscription entitlement helpers (StoreKit-ready, v1-safe)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Optional

PLAN_CORE = "core"
PLAN_STUDIO = "studio"
CAPABILITIES = ("visual", "audio", "video", "animation")

STUDIO_MONTHLY = "com.metacortexstudio.promptorchestrator.studio.monthly"
STUDIO_YEARLY = "com.metacortexstudio.promptorchestrator.studio.yearly"
STUDIO_PRODUCT_IDS = (STUDIO_MONTHLY, STUDIO_YEARLY)

_TRUTHY = {"1", "true", "yes", "y", "on"}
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


def _dev_override_plan() -> Optional[str]:
    if not _dev_mode_enabled():
        return None
    return _env_plan()


def _resolve_helper_path() -> Optional[Path]:
    root = Path(__file__).resolve().parents[2]
    candidate = root / "desktop" / "storekit_entitlements"
    if candidate.exists():
        return candidate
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


def _default_payload(source: str = "storekit2") -> dict:
    return {
        "plan": PLAN_CORE,
        "checked_product_ids": list(STUDIO_PRODUCT_IDS),
        "active_product_ids": [],
        "ts_utc": "",
        "source": source,
    }


def _normalize_helper_payload(data: dict) -> dict:
    checked = set(map(str, data.get("checked_product_ids") or []))
    checked.update(STUDIO_PRODUCT_IDS)
    active = set(map(str, data.get("active_product_ids") or []))
    active = active.intersection(STUDIO_PRODUCT_IDS)
    plan = PLAN_STUDIO if active else PLAN_CORE
    return {
        "plan": plan,
        "checked_product_ids": sorted(checked),
        "active_product_ids": sorted(active),
        "ts_utc": str(data.get("ts_utc") or ""),
        "source": str(data.get("source") or "storekit2"),
    }


def _run_storekit_helper() -> dict:
    if sys.platform != "darwin":
        return _default_payload(source="storekit2")
    helper = _resolve_helper_path()
    if not helper:
        return _default_payload(source="storekit2")
    if helper.suffix == ".swift":
        cmd = ["/usr/bin/xcrun", "swift", str(helper)]
    else:
        cmd = [str(helper)]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
    except Exception:  # noqa: BLE001
        return _default_payload(source="storekit2")
    data = _parse_helper_output(result.stdout or "")
    if not data:
        return _default_payload(source="storekit2")
    return _normalize_helper_payload(data)


def get_plan() -> str:
    override = _dev_override_plan()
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
    checked = set(STUDIO_PRODUCT_IDS)
    active = set()
    ts_utc = ""
    source = None
    if _CACHE:
        checked.update(map(str, _CACHE.get("checked_product_ids", [])))
        active.update(map(str, _CACHE.get("active_product_ids", [])))
        ts_utc = str(_CACHE.get("ts_utc") or "")
        source = _CACHE.get("source")
    return {
        "plan": plan,
        "capabilities": {cap: (cap in ("visual", "audio") or plan == PLAN_STUDIO) for cap in CAPABILITIES},
        "checked_product_ids": sorted(checked),
        "active_product_ids": sorted(active.intersection(STUDIO_PRODUCT_IDS)),
        "ts_utc": ts_utc,
        "source": source,
    }


def refresh_entitlements() -> dict:
    global _CACHE  # noqa: PLW0603
    override = _dev_override_plan()
    if override:
        data = {
            "plan": override,
            "checked_product_ids": list(STUDIO_PRODUCT_IDS),
            "active_product_ids": list(STUDIO_PRODUCT_IDS) if override == PLAN_STUDIO else [],
            "ts_utc": "",
            "source": "dev_override",
        }
    else:
        data = _run_storekit_helper()
    _CACHE = data
    plan = _normalize_plan(data.get("plan"))
    checked = set(map(str, data.get("checked_product_ids", [])))
    checked.update(STUDIO_PRODUCT_IDS)
    active = set(map(str, data.get("active_product_ids", []))).intersection(STUDIO_PRODUCT_IDS)
    return {
        "plan": plan,
        "capabilities": {cap: (cap in ("visual", "audio") or plan == PLAN_STUDIO) for cap in CAPABILITIES},
        "checked_product_ids": sorted(checked),
        "active_product_ids": sorted(active),
        "ts_utc": str(data.get("ts_utc") or ""),
        "source": data.get("source"),
    }
