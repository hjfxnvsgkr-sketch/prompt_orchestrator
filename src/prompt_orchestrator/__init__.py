"""Prompt Orchestrator (Windows-first) runtime package."""

from pathlib import Path
import os

# Shared base paths for convenience across modules.
ROOT = Path(__file__).resolve().parents[2]
# Default to user-writable Downloads tree; fall back to packaged paths only if explicitly overridden.
DEFAULT_BASE = Path.home() / "Downloads" / "PromptOrchestrator"
DATA_DIR = Path(os.environ.get("PO_DATA_ROOT", DEFAULT_BASE / "data"))
LOG_DIR = Path(os.environ.get("PO_LOG_DIR", DEFAULT_BASE / "logs"))
SAMPLES_DIR = Path(os.environ.get("PO_SAMPLES_DIR", DEFAULT_BASE / "samples"))
PRESET_DIR = DATA_DIR / "presets"

# Ensure directories exist to avoid permission issues when running from a read-only bundle.
for _dir in (DATA_DIR, LOG_DIR, SAMPLES_DIR, PRESET_DIR):
    try:
        _dir.mkdir(parents=True, exist_ok=True)
    except Exception:
        pass

__all__ = ["ROOT", "DATA_DIR", "LOG_DIR", "SAMPLES_DIR", "PRESET_DIR"]
