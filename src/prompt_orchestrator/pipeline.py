"""Routing pipeline for Prompt Orchestrator (Windows-first).

The pipeline performs lightweight prompt classification, assigns a target route,
and runs stub processing such as mock image upscaling (Pillow resize/filter) or
audio placeholder generation. Results are written under `samples/output/` and
mirrored into a manifest entry for downstream tooling.
Default output root is `~/Downloads/PromptOrchestrator/output` unless
`PO_OUTPUT_ROOT` is set.
"""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional

import anyio

from . import LOG_DIR, SAMPLES_DIR
from .classifier import detect_modality
from .entitlements import read_plan_from_env, has_capability_animation, has_capability_video
from .exporters import export_to_godot, export_to_unity
from .providers import generate_stub_audio, render_image
from .presets import Preset, PresetStore


MODALITY_KEYWORDS = {
    "visual": ("image", "sprite", "texture", "icon", "render", "sheet"),
    "audio": ("audio", "sound", "sfx", "music", "voice", "tts"),
    "game": ("unity", "godot", "engine", "game", "level", "scene"),
}

ROUTE_MAP = {
    "visual": "image_orchestrator",
    "audio": "audio_processing",
    "video": "video_processing",
    "animation": "animation_processing",
    "game": "game_export",
    "auto": "default",
}


@dataclass
class PipelineResult:
    job_id: str
    modality: str
    route: str
    output_path: Path
    manifest_entry: Dict[str, object]


class PromptPipeline:
    def __init__(
        self,
        preset_store: PresetStore,
        output_root: Optional[Path] = None,
        log_path: Optional[Path] = None,
    ):
        self.preset_store = preset_store
        default_output = Path(os.getenv("PO_OUTPUT_ROOT", Path.home() / "Downloads" / "PromptOrchestrator" / "output"))
        self.output_root = output_root or default_output
        self.output_root.mkdir(parents=True, exist_ok=True)

        # Ensure log directory is user-writable (Downloads/PromptOrchestrator/logs by default).
        log_dir = Path(os.getenv("PO_LOG_DIR", Path.home() / "Downloads" / "PromptOrchestrator" / "logs"))
        log_dir.mkdir(parents=True, exist_ok=True)
        self.log_dir = log_dir
        self.logger = logging.getLogger("prompt_orchestrator.pipeline")
        self.logger.setLevel(logging.INFO)

        handler_path = log_path or (self.log_dir / "pipeline_sample.log")
        handler_path.parent.mkdir(parents=True, exist_ok=True)
        handler = logging.FileHandler(handler_path, encoding="utf-8")
        formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
        handler.setFormatter(formatter)
        if not self.logger.handlers:
            self.logger.addHandler(handler)
        self.logger.propagate = False

    def classify(self, prompt: str) -> str:
        # Delegate to shared classifier to guarantee "visual" or "audio" (never "auto").
        return detect_modality(prompt)

    def route_for(self, modality: str) -> str:
        return ROUTE_MAP.get(modality, ROUTE_MAP["auto"])

    def _ensure_output_dir(self, job_id: str) -> Path:
        path = self.output_root / job_id
        path.mkdir(parents=True, exist_ok=True)
        return path

    def process(self, job: "Job", preset_name: Optional[str] = None) -> PipelineResult:  # noqa: F821
        preset = self.preset_store.resolve(preset_name or job.preset or job.modality)
        modality = job.modality if job.modality not in (None, "", "auto") else self.classify(job.prompt)
        plan = read_plan_from_env()
        if modality == "video" and not has_capability_video(plan):
            raise ValueError("upgrade_required: video")
        if modality == "animation" and not has_capability_animation(plan):
            raise ValueError("upgrade_required: animation")
        route = self.route_for(modality)
        if job.target_dir:
            try:
                output_dir = Path(job.target_dir)
            except Exception:
                output_dir = self._ensure_output_dir(job.id)
        else:
            output_dir = self._ensure_output_dir(job.id)
        if modality == "visual":
            output_path = anyio.run(render_image, job.prompt, job.id, output_dir)
        elif modality == "audio":
            output_path = output_dir / "audio_stub.txt"
            generate_stub_audio(job.prompt, output_path)
        elif modality == "video":
            output_path = output_dir / "video_stub.txt"
            output_path.write_text(f"Video stub output\nPrompt: {job.prompt}\n", encoding="utf-8")
        elif modality == "animation":
            output_path = output_dir / "animation_stub.txt"
            output_path.write_text(f"Animation stub output\nPrompt: {job.prompt}\n", encoding="utf-8")
        else:
            output_path = output_dir / "result.txt"
            output_path.write_text(f"Processed prompt for route {route}\nPreset: {preset.name}", encoding="utf-8")

        export_meta: Dict[str, object] = {}
        if modality == "visual":
            export_meta["unity"] = export_to_unity(output_path)
            export_meta["godot"] = export_to_godot(output_path)

        manifest_entry = {
            "id": job.id,
            "prompt": job.prompt,
            "modality": modality,
            "route": route,
            "preset": preset.name,
            "output_path": str(output_path),
            "submitter": job.submitter,
            "target_dir": job.target_dir,
            "timestamp": datetime.utcnow().isoformat(),
            "export": export_meta,
        }

        self.logger.info("Job %s -> %s (%s) preset=%s output=%s", job.id, modality, route, preset.name, output_path)
        return PipelineResult(job_id=job.id, modality=modality, route=route, output_path=output_path, manifest_entry=manifest_entry)
