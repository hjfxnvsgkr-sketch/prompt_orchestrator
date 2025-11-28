"""Routing pipeline for Prompt Orchestrator (Windows-first).

The pipeline performs lightweight prompt classification, assigns a target route,
and runs stub processing such as mock image upscaling (Pillow resize/filter) or
audio placeholder generation. Results are written under `samples/output/` and
mirrored into a manifest entry for downstream tooling.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional, Tuple

from PIL import Image, ImageFilter

from . import LOG_DIR, SAMPLES_DIR
from .exporters import export_to_godot, export_to_unity
from .presets import Preset, PresetStore


MODALITY_KEYWORDS = {
    "visual": ("image", "sprite", "texture", "icon", "render", "sheet"),
    "audio": ("audio", "sound", "sfx", "music", "voice", "tts"),
    "game": ("unity", "godot", "engine", "game", "level", "scene"),
}

ROUTE_MAP = {
    "visual": "image_orchestrator",
    "audio": "audio_processing",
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
    def __init__(self, preset_store: PresetStore, output_root: Optional[Path] = None, log_path: Optional[Path] = None):
        self.preset_store = preset_store
        self.output_root = output_root or (SAMPLES_DIR / "output")
        self.output_root.mkdir(parents=True, exist_ok=True)

        LOG_DIR.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger("prompt_orchestrator.pipeline")
        self.logger.setLevel(logging.INFO)

        handler_path = log_path or (LOG_DIR / "pipeline_sample.log")
        handler_path.parent.mkdir(parents=True, exist_ok=True)
        handler = logging.FileHandler(handler_path, encoding="utf-8")
        formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
        handler.setFormatter(formatter)
        if not self.logger.handlers:
            self.logger.addHandler(handler)
        self.logger.propagate = False

    def classify(self, prompt: str) -> str:
        text = prompt.lower()
        scores: Dict[str, int] = {}
        for modality, keywords in MODALITY_KEYWORDS.items():
            scores[modality] = sum(1 for word in keywords if word in text)
        best_modality = max(scores, key=scores.get)
        if scores[best_modality] == 0:
            return "auto"
        return best_modality

    def route_for(self, modality: str) -> str:
        return ROUTE_MAP.get(modality, ROUTE_MAP["auto"])

    def _ensure_output_dir(self, job_id: str) -> Path:
        path = self.output_root / job_id
        path.mkdir(parents=True, exist_ok=True)
        return path

    def _mock_upscale(self, output_dir: Path, preset: Preset) -> Path:
        # Generate a placeholder image and apply a light blur to mimic processing.
        target_size: Tuple[int, int] = tuple(preset.config.get("target_size", (512, 512)))  # type: ignore[arg-type]
        color = preset.config.get("tint", "#3a86ff")
        path = output_dir / "preview.png"
        image = Image.new("RGB", target_size, color=color)
        image = image.filter(ImageFilter.SMOOTH_MORE)
        image.save(path)
        return path

    def _mock_audio(self, output_dir: Path, preset: Preset, prompt: str) -> Path:
        path = output_dir / "audio_stub.txt"
        path.write_text(
            f"Audio rendering placeholder\nPrompt: {prompt}\nPreset: {preset.name}\nSuggested format: {preset.config.get('format', 'wav')}\n",
            encoding="utf-8",
        )
        return path

    def process(self, job: "Job", preset_name: Optional[str] = None) -> PipelineResult:  # noqa: F821
        preset = self.preset_store.resolve(preset_name or job.preset or job.modality)
        modality = job.modality if job.modality not in (None, "", "auto") else self.classify(job.prompt)
        route = self.route_for(modality)
        output_dir = self._ensure_output_dir(job.id)

        if modality == "visual":
            output_path = self._mock_upscale(output_dir, preset)
        elif modality == "audio":
            output_path = self._mock_audio(output_dir, preset, job.prompt)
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
