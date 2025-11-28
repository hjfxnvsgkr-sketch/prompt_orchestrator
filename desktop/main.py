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
from pathlib import Path
from typing import List, Optional

import multipart  # ensure python-multipart packaged
import uvicorn
import webview

SERVER_HOST = "127.0.0.1"
SERVER_PORT = 8060


if getattr(sys, "frozen", False):
    exe_dir = Path(sys.executable).resolve().parent
    resources_dir = exe_dir.parent / "Resources"
    RESOURCES_ROOT = resources_dir if resources_dir.exists() else exe_dir
else:
    RESOURCES_ROOT = Path(__file__).resolve().parent.parent

# Ensure server.py is importable
if str(RESOURCES_ROOT) not in sys.path:
    sys.path.insert(0, str(RESOURCES_ROOT))

import server  # type: ignore


class WorkerAPI:
    """Bridge exposed to the webview to start/stop the worker."""

    def __init__(self, root: Path) -> None:
        self._root = root
        self._proc: Optional[subprocess.Popen] = None

    def start_worker(
        self,
        api_url=None,
        worker_id: str = "desktop-worker",
        modalities: Optional[List[str]] = None,
        routes: Optional[List[str]] = None,
        image_api_key: Optional[str] = None,
        image_endpoint: Optional[str] = None,
        audio_api_key: Optional[str] = None,
        audio_endpoint: Optional[str] = None,
        animation_api_key: Optional[str] = None,
        animation_endpoint: Optional[str] = None,
        video_api_key: Optional[str] = None,
        video_endpoint: Optional[str] = None,
        **kwargs,
    ) -> str:
        # Support receiving a single dict from JS.
        if isinstance(api_url, dict):
            payload = api_url
            api_url = payload.get("api_url")
            worker_id = payload.get("worker_id", worker_id)
            modalities = payload.get("modalities", modalities)
            routes = payload.get("routes", routes)
            image_api_key = payload.get("image_api_key", image_api_key)
            image_endpoint = payload.get("image_endpoint", image_endpoint)
            audio_api_key = payload.get("audio_api_key", audio_api_key)
            audio_endpoint = payload.get("audio_endpoint", audio_endpoint)
            animation_api_key = payload.get("animation_api_key", animation_api_key)
            animation_endpoint = payload.get("animation_endpoint", animation_endpoint)
            video_api_key = payload.get("video_api_key", video_api_key)
            video_endpoint = payload.get("video_endpoint", video_endpoint)
        if isinstance(modalities, str):
            modalities = [m.strip() for m in modalities.split(",") if m.strip()]
        if isinstance(routes, str):
            routes = [r.strip() for r in routes.split(",") if r.strip()]
        if not api_url:
            raise ValueError("api_url is required")
        if routes is None and modalities:
            # default routes inferred from supported modalities
            routes = []
            if "visual" in modalities:
                routes.append("image_orchestrator")
            if "audio" in modalities:
                routes.append("audio_processing")
            if "animation" in modalities:
                routes.append("animation_processing")
            if "video" in modalities:
                routes.append("video_processing")
        if modalities and "visual" in modalities and not image_api_key:
            raise ValueError("Image API key is required for visual jobs.")
        if modalities and "audio" in modalities and not audio_api_key:
            raise ValueError("Audio API key is required for audio jobs.")
        if modalities and "animation" in modalities and not animation_api_key:
            raise ValueError("Animation API key is required for animation jobs.")
        if modalities and "video" in modalities and not video_api_key:
            raise ValueError("Video API key is required for video jobs.")
        self.stop_worker()
        env = dict(**os.environ)  # type: ignore[name-defined]
        if image_api_key:
            env["LEONARDO_API_KEY"] = image_api_key
        if image_endpoint:
            env["IMAGE_AI_ENDPOINT"] = image_endpoint
        if audio_api_key:
            env["AUDIO_API_KEY"] = audio_api_key
        if audio_endpoint:
            env["AUDIO_API_ENDPOINT"] = audio_endpoint
        if animation_api_key:
            env["ANIMATION_API_KEY"] = animation_api_key
        if animation_endpoint:
            env["ANIMATION_API_ENDPOINT"] = animation_endpoint
        if video_api_key:
            env["VIDEO_API_KEY"] = video_api_key
        if video_endpoint:
            env["VIDEO_API_ENDPOINT"] = video_endpoint

        args = [
            sys.executable,
            str(self._root / "jobs_worker.py"),
            "--host",
            api_url,
            "--worker-id",
            worker_id,
        ]
        if modalities:
            args.extend(["--modalities", ",".join(modalities)])
        if routes:
            args.extend(["--routes", ",".join(routes)])
        self._proc = subprocess.Popen(args, env=env)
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
