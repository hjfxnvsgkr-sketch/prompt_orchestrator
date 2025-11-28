"""Prompt Orchestrator (Windows-first) runtime package."""

from pathlib import Path

# Shared base paths for convenience across modules.
ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
LOG_DIR = ROOT / "logs"
SAMPLES_DIR = ROOT / "samples"
PRESET_DIR = DATA_DIR / "presets"

__all__ = ["ROOT", "DATA_DIR", "LOG_DIR", "SAMPLES_DIR", "PRESET_DIR"]
