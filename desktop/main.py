#!/usr/bin/env python3
"""Standalone desktop launcher for Prompt Orchestrator.

- Spins up the FastAPI server on localhost:8060
- Opens a desktop window hosting the kiosk UI via pywebview
"""

from __future__ import annotations

import os
import sys
import subprocess
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional
import importlib.util

import multipart  # ensure python-multipart packaged
import uvicorn
import webview

SERVER_HOST = "127.0.0.1"
DEFAULT_PORT = "8070" if sys.platform.startswith("win") else "8060"
SERVER_PORT = int(os.environ.get("PO_DESKTOP_PORT", DEFAULT_PORT))
WORKER_BOOT_FLAG = "--worker-bootstrap"


if getattr(sys, "frozen", False):
    exe_dir = Path(sys.executable).resolve().parent
    resources_dir = exe_dir.parent / "Resources"
    RESOURCES_ROOT = resources_dir if resources_dir.exists() else exe_dir
else:
    RESOURCES_ROOT = Path(__file__).resolve().parent.parent

# Ensure server.py is importable
if str(RESOURCES_ROOT) not in sys.path:
    sys.path.insert(0, str(RESOURCES_ROOT))

src_dir = RESOURCES_ROOT / "src"
if src_dir.exists() and str(src_dir) not in sys.path:
    sys.path.insert(0, str(src_dir))


def _maybe_run_worker_bootstrap() -> None:
    if WORKER_BOOT_FLAG in sys.argv:
        flag_index = sys.argv.index(WORKER_BOOT_FLAG)
        worker_args = sys.argv[flag_index + 1 :]
        try:
            from jobs_worker import main as worker_main  # type: ignore
        except ImportError:
            candidate = RESOURCES_ROOT / "jobs_worker.py"
            if not candidate.exists():
                raise
            spec = importlib.util.spec_from_file_location("jobs_worker", candidate)
            if spec is None or spec.loader is None:  # pragma: no cover
                raise
            module = importlib.util.module_from_spec(spec)
            sys.modules["jobs_worker"] = module
            spec.loader.exec_module(module)  # type: ignore[attr-defined]
            worker_main = module.main  # type: ignore[attr-defined]

        raise SystemExit(worker_main(worker_args))


_maybe_run_worker_bootstrap()

try:
    from prompt_orchestrator import server as server  # type: ignore
except Exception:
    import server  # type: ignore

try:
    from prompt_orchestrator import entitlements as entitlements  # type: ignore
except Exception:
    import entitlements  # type: ignore


def _entitlement_snapshot() -> dict:
    try:
        return entitlements.snapshot()
    except Exception:
        return {
            "plan": "core",
            "allow_video": False,
            "allow_animation": False,
            "capabilities": {"visual": True, "audio": True, "video": False, "animation": False},
        }


class WorkerAPI:
    """Bridge exposed to the webview to start/stop the worker."""

    def __init__(self, root: Path) -> None:
        self._root = root
        self._proc: Optional[subprocess.Popen] = None

    def start_worker(
        self,
        api_url=None,
        image_api_key: Optional[str] = None,
        image_endpoint: Optional[str] = None,
        image_ai_endpoint: Optional[str] = None,
        audio_api_key: Optional[str] = None,
        audio_endpoint: Optional[str] = None,
        modalities: Optional[List[str]] = None,
        **kwargs,
    ) -> str:
        # Support receiving a single dict from JS.
        if isinstance(api_url, dict):
            payload = api_url
            api_url = payload.get("api_url")
            image_api_key = payload.get("image_api_key", image_api_key)
            image_endpoint = payload.get("image_endpoint", image_endpoint)
            image_ai_endpoint = payload.get("image_ai_endpoint", image_ai_endpoint)
            audio_api_key = payload.get("audio_api_key", audio_api_key)
            audio_endpoint = payload.get("audio_endpoint", audio_endpoint)
            modalities = payload.get("modalities", modalities)
        routes: Optional[List[str]] = None
        if not api_url:
            raise ValueError("api_url is required")

        def _parse_modalities(value: Optional[object]) -> List[str]:
            if not value:
                return []
            if isinstance(value, str):
                items = value.split(",")
            elif isinstance(value, (list, tuple)):
                items = value
            else:
                return []
            return [str(item).strip().lower() for item in items if str(item).strip()]

        requested = _parse_modalities(modalities)
        plan = entitlements.read_plan_from_env()
        allowed = {"visual", "audio"}
        if entitlements.has_capability_video(plan):
            allowed.add("video")
        if entitlements.has_capability_animation(plan):
            allowed.add("animation")
        effective_modalities = [m for m in requested if m in allowed] if requested else ["visual", "audio"]
        if not effective_modalities:
            effective_modalities = ["visual", "audio"]
        if routes is None:
            # default routes inferred from supported modalities
            routes = []
            if "visual" in effective_modalities:
                routes.append("image_orchestrator")
            if "audio" in effective_modalities:
                routes.append("audio_processing")
            if "animation" in effective_modalities:
                routes.append("animation_processing")
            if "video" in effective_modalities:
                routes.append("video_processing")
        self.stop_worker()
        env = dict(**os.environ)  # type: ignore[name-defined]
        if image_api_key:
            env["IMAGE_API_KEY"] = image_api_key
        resolved_image_endpoint = image_ai_endpoint or image_endpoint
        if resolved_image_endpoint:
            env["IMAGE_AI_ENDPOINT"] = resolved_image_endpoint
            env.setdefault("IMAGE_API_ENDPOINT", resolved_image_endpoint)
            env.setdefault("IMAGE_ENDPOINT", resolved_image_endpoint)
        if audio_api_key:
            env["AUDIO_API_KEY"] = audio_api_key
        if audio_endpoint:
            env["AUDIO_ENDPOINT"] = audio_endpoint
            env.setdefault("AUDIO_API_ENDPOINT", audio_endpoint)
        has_provider_key = any([image_api_key, audio_api_key])
        if has_provider_key:
            env.setdefault("PO_REAL_PROVIDERS", "1")
        else:
            env.setdefault("PO_REAL_PROVIDERS", "0")
        env.setdefault("PO_PROCESS_MODE", "worker")
        downloads_root = Path.home() / "Downloads" / "PromptOrchestrator"
        env.setdefault("PO_OUTPUT_ROOT", str(downloads_root / "output"))
        env.setdefault("PO_WORKER_LOG", str(downloads_root / "jobs_worker.log"))
        env["PO_PLAN"] = plan
        env["PO_ALLOW_VIDEO"] = os.environ.get("PO_ALLOW_VIDEO", "0")
        env["PO_ALLOW_ANIMATION"] = os.environ.get("PO_ALLOW_ANIMATION", "0")
        # Ensure worker can import prompt_orchestrator when running from a bundled app.
        existing_path = env.get("PYTHONPATH", "")
        root_path = str(RESOURCES_ROOT)
        env["PYTHONPATH"] = f"{root_path}{os.pathsep}{existing_path}" if existing_path else root_path

        # Use the app binary in worker-bootstrap mode so PyInstaller builds can launch the worker without a separate interpreter.
        args = [sys.executable, WORKER_BOOT_FLAG, "--host", api_url, "--worker-id", "desktop-worker"]
        if effective_modalities:
            args.extend(["--modalities", ",".join(effective_modalities)])
        if routes:
            args.extend(["--routes", ",".join(routes)])

        # Capture stdout/stderr to the worker log so early import errors are visible without a terminal.
        log_path = Path(env["PO_WORKER_LOG"])
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log_file = log_path.open("a", encoding="utf-8")
        self._proc = subprocess.Popen(args, env=env, stdout=log_file, stderr=subprocess.STDOUT)
        return f"Worker started (pid {self._proc.pid})"

    def stop_worker(self) -> str:
        if self._proc and self._proc.poll() is None:
            self._proc.terminate()
            try:
                self._proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self._proc.kill()
        self._proc = None
        return "Worker stopped"

    def get_entitlements(self) -> dict:
        return _entitlement_snapshot()

    def refresh_entitlements(self) -> dict:
        try:
            if hasattr(entitlements, "refresh_entitlements"):
                return entitlements.refresh_entitlements()
        except Exception:
            pass
        return _entitlement_snapshot()

    def _studio_stub(self, message: str) -> dict:
        ts_utc = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
        return {
            "ok": False,
            "message": message,
            "plan": "core",
            "active_product_ids": [],
            "checked_product_ids": [
                "com.metacortexstudio.promptorchestrator.studio.monthly",
                "com.metacortexstudio.promptorchestrator.studio.yearly",
            ],
            "ts_utc": ts_utc,
            "source": "stub",
        }

    def studio_refresh_entitlements(self) -> dict:
        try:
            if hasattr(entitlements, "run_storekit_action"):
                return entitlements.run_storekit_action("refresh")
        except Exception:
            pass
        return self._studio_stub("StoreKit helper unavailable.")

    def studio_restore(self) -> dict:
        try:
            if hasattr(entitlements, "run_storekit_action"):
                return entitlements.run_storekit_action("restore")
        except Exception:
            pass
        return self._studio_stub("Restore failed: StoreKit helper unavailable.")

    def studio_purchase(self, payload=None) -> dict:
        product_id = None
        if isinstance(payload, dict):
            product_id = payload.get("product_id")
        elif isinstance(payload, str):
            product_id = payload
        if not product_id:
            return self._studio_stub("Missing product_id for purchase.")
        try:
            if hasattr(entitlements, "run_storekit_action"):
                return entitlements.run_storekit_action("purchase", product_id=product_id)
        except Exception:
            pass
        return self._studio_stub("Purchase failed: StoreKit helper unavailable.")


def _resolve_kiosk_index() -> Path:
    path = RESOURCES_ROOT / "kiosk" / "index.html"
    if path.exists():
        return path
    # Fallback to dev layout
    path = Path(__file__).resolve().parent.parent / "kiosk" / "index.html"
    if path.exists():
        return path
    raise FileNotFoundError(f"Kiosk UI not found under {RESOURCES_ROOT}")


def run_server() -> None:
    config = uvicorn.Config(
        server.app,  # type: ignore[attr-defined]
        host=SERVER_HOST,
        port=SERVER_PORT,
        reload=False,
        log_level="info",
    )
    server_instance = uvicorn.Server(config)
    server_instance.run()


def main() -> None:
    # Ensure backend defaults to worker mode and writes to a user-writable location.
    downloads_root = Path.home() / "Downloads" / "PromptOrchestrator"
    os.environ.setdefault("PO_PROCESS_MODE", "worker")
    os.environ.setdefault("PO_OUTPUT_ROOT", str(downloads_root / "output"))
    os.environ.setdefault("PO_WORKER_LOG", str(downloads_root / "jobs_worker.log"))

    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()

    # Give server a moment to boot before loading UI
    time.sleep(1.0)
    html_path = _resolve_kiosk_index()

    api = WorkerAPI(RESOURCES_ROOT)
    window = webview.create_window(
        "Prompt Orchestrator",
        html_path.as_uri(),
        width=1280,
        height=800,
        js_api=api,
    )
    if sys.platform.startswith("win"):
        gui_backend = "edgechromium"
    elif sys.platform == "darwin":
        gui_backend = "cocoa"
    else:
        gui_backend = None
    webview.start(gui=gui_backend)


if __name__ == "__main__":
    main()
