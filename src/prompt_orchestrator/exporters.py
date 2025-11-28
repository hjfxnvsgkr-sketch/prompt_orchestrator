"""Stub exporters for Unity/Godot pipelines."""

from __future__ import annotations

from pathlib import Path
from typing import Dict


def export_to_unity(asset_path: Path) -> Dict[str, str]:
    """Return metadata that mimics a Unity .meta entry."""
    return {
        "type": "unity_meta",
        "source": str(asset_path),
        "note": "TODO: integrate Unity importer pipeline",
    }


def export_to_godot(asset_path: Path) -> Dict[str, str]:
    """Return metadata that mimics a Godot resource entry."""
    return {
        "type": "godot_resource",
        "source": str(asset_path),
        "note": "TODO: integrate Godot atlas/tres builder",
    }
