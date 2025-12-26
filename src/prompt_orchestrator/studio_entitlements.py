"""Studio subscription entitlement helpers (StoreKit-ready, v1-safe)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

PLAN_CORE = "core"
PLAN_STUDIO = "studio"
CAPABILITIES = ("visual", "audio", "video", "animation")

STUDIO_MONTHLY = "com.metacortexstudio.promptorchestrator.studio.monthly"
STUDIO_YEARLY = "com.metacortexstudio.promptorchestrator.studio.yearly"
STUDIO_PRODUCT_IDS = (STUDIO_MONTHLY, STUDIO_YEARLY)
SOURCE_STOREKIT = "storekit"
SOURCE_STUB = "stub"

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


def _now_iso_utc() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _default_payload(source: str = "storekit2") -> dict:
    return {
        "plan": PLAN_CORE,
        "checked_product_ids": list(STUDIO_PRODUCT_IDS),
        "active_product_ids": [],
        "ts_utc": "",
        "source": source,
    }


def _action_payload(
    *,
    ok: bool,
    message: str,
    checked: set[str],
    active: set[str],
    ts_utc: str,
    source: str,
) -> dict:
    plan = PLAN_STUDIO if active else PLAN_CORE
    return {
        "ok": ok,
        "message": message,
        "plan": plan,
        "checked_product_ids": sorted(checked),
        "active_product_ids": sorted(active),
        "ts_utc": ts_utc,
        "source": source,
    }


def _normalize_source(raw_source: Optional[str]) -> str:
    source = (raw_source or "").strip().lower()
    if source.startswith("storekit"):
        return SOURCE_STOREKIT
    if source == SOURCE_STUB:
        return SOURCE_STUB
    return SOURCE_STOREKIT


def _normalize_helper_payload(data: dict) -> dict:
    checked = set(map(str, data.get("checked_product_ids") or []))
    checked.update(STUDIO_PRODUCT_IDS)
    active = set(map(str, data.get("active_product_ids") or []))
    active = active.intersection(STUDIO_PRODUCT_IDS)
    ok = data.get("ok")
    if ok is None:
        ok = True
    message = str(data.get("message") or ("Studio subscription active." if active else "No active Studio subscription found."))
    ts_utc = str(data.get("ts_utc") or _now_iso_utc())
    source = _normalize_source(str(data.get("source") or SOURCE_STOREKIT))
    return _action_payload(
        ok=bool(ok),
        message=message,
        checked=checked,
        active=active,
        ts_utc=ts_utc,
        source=source,
    )


def _default_action_payload(message: str, ok: bool = False) -> dict:
    checked = set(STUDIO_PRODUCT_IDS)
    active: set[str] = set()
    return _action_payload(
        ok=ok,
        message=message,
        checked=checked,
        active=active,
        ts_utc=_now_iso_utc(),
        source=SOURCE_STUB,
    )


def _run_storekit_action(action: str = "refresh", product_id: Optional[str] = None) -> dict:
    if sys.platform != "darwin":
        return _default_action_payload("StoreKit not available on this platform.")
    helper = _resolve_helper_path()
    if not helper:
        return _default_action_payload("StoreKit helper not available.")
    action = (action or "refresh").strip().lower()
    if helper.suffix == ".swift":
        cmd = ["/usr/bin/xcrun", "swift", str(helper), action]
    else:
        cmd = [str(helper), action]
    if product_id:
        cmd.append(str(product_id))
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
    except Exception:  # noqa: BLE001
        return _default_action_payload("StoreKit helper failed to execute.")
    data = _parse_helper_output(result.stdout or "")
    if not data:
        return _default_action_payload("StoreKit helper returned no data.")
    return _normalize_helper_payload(data)


def run_storekit_action(action: str, product_id: Optional[str] = None) -> dict:
    """Run a user-initiated StoreKit action and return the stable JSON payload."""
    global _CACHE  # noqa: PLW0603
    override = _dev_override_plan()
    if override:
        checked = set(STUDIO_PRODUCT_IDS)
        active = set(STUDIO_PRODUCT_IDS) if override == PLAN_STUDIO else set()
        data = _action_payload(
            ok=True,
            message=f"Dev override: plan set to {override}.",
            checked=checked,
            active=active,
            ts_utc=_now_iso_utc(),
            source=SOURCE_STUB,
        )
    else:
        data = _run_storekit_action(action=action, product_id=product_id)
    _CACHE = {
        "plan": data.get("plan"),
        "checked_product_ids": data.get("checked_product_ids"),
        "active_product_ids": data.get("active_product_ids"),
        "ts_utc": data.get("ts_utc"),
        "source": data.get("source"),
    }
    return data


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
        action_data = _run_storekit_action(action="refresh")
        data = {
            "plan": action_data.get("plan", PLAN_CORE),
            "checked_product_ids": action_data.get("checked_product_ids", list(STUDIO_PRODUCT_IDS)),
            "active_product_ids": action_data.get("active_product_ids", []),
            "ts_utc": action_data.get("ts_utc", ""),
            "source": action_data.get("source"),
        }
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
