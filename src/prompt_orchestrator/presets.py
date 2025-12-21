"""Preset loader for Prompt Orchestrator."""

from __future__ import annotations

import json
from dataclasses import dataclass
import os
from pathlib import Path
from typing import Dict, Iterable, List, Optional

import yaml

from . import PRESET_DIR


DEFAULT_PRESETS: Dict[str, Dict[str, object]] = {
    "visual": {
        "description": "Default visual pipeline (resize + light denoise).",
        "target_size": [768, 768],
        "upscaler": "mock-upscale",
        "tint": "#2a9d8f",
        "output_format": "png",
    },
    "audio": {
        "description": "Default audio pipeline (placeholder synthesis).",
        "format": "wav",
        "sample_rate": 44100,
        "channels": 2,
    },
    "video": {
        "description": "Video workload placeholder preset.",
        "format": "mp4",
        "fps": 24,
    },
    "animation": {
        "description": "Animation workload placeholder preset.",
        "format": "gif",
        "fps": 12,
    },
    "game": {
        "description": "Game export placeholder preset.",
        "engine": "unity",
        "atlas_padding": 4,
    },
}


@dataclass
class Preset:
    name: str
    kind: str
    config: Dict[str, object]

    def to_json(self) -> str:
        return json.dumps({"name": self.name, "kind": self.kind, "config": self.config}, indent=2)


class PresetStore:
    def __init__(self, preset_dir: Optional[Path] = None):
        if preset_dir is not None:
            base = preset_dir
        else:
            # Default to a user-writable location to avoid read-only bundle paths.
            data_root = Path(os.environ.get("PO_DATA_ROOT", Path.home() / "Downloads" / "PromptOrchestrator"))
            base = data_root / "presets"
        self.preset_dir = base
        self.preset_dir.mkdir(parents=True, exist_ok=True)
        self._seed_defaults()

    def _seed_defaults(self) -> None:
        for name, cfg in DEFAULT_PRESETS.items():
            path = self.preset_dir / f"{name}.yaml"
            if path.exists():
                continue
            path.write_text(yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8")

    def list_presets(self) -> List[Preset]:
        presets: List[Preset] = []
        for path in sorted(self.preset_dir.glob("*.yaml")):
            loaded = self._load_file(path)
            if loaded:
                presets.append(loaded)
        return presets

    def _load_file(self, path: Path) -> Optional[Preset]:
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        except Exception:
            return None
        config = data if isinstance(data, dict) else {}
        kind = config.get("kind") or path.stem
        return Preset(name=path.stem, kind=str(kind), config=config)

    def load(self, name: str) -> Preset:
        path = self.preset_dir / f"{name}.yaml"
        if not path.exists():
            raise FileNotFoundError(f"Preset not found: {name}")
        preset = self._load_file(path)
        if not preset:
            raise ValueError(f"Preset file invalid: {path}")
        return preset

    def resolve(self, name_or_kind: str) -> Preset:
        # Try direct file match first.
        target = self.preset_dir / f"{name_or_kind}.yaml"
        if target.exists():
            preset = self._load_file(target)
            if preset:
                return preset
        # Fall back to default by modality/kind.
        fallback = DEFAULT_PRESETS.get(name_or_kind) or DEFAULT_PRESETS.get("visual")
        return Preset(name=name_or_kind, kind=name_or_kind, config=fallback or {})

    def reload(self, names: Optional[Iterable[str]] = None) -> List[Preset]:
        if not names:
            return self.list_presets()
        return [self.load(name) for name in names]
