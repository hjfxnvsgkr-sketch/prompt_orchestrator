from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from prompt_orchestrator.classifier import normalize_modality  # type: ignore  # noqa: E402


def test_visual_prompts():
    assert (
        normalize_modality(
            "auto",
            "High-res concept art of a cozy sci-fi reading corner for kids, soft blue lighting, floating hologram books.",
        )
        == "visual"
    )
    assert (
        normalize_modality(
            "auto",
            "Pixel-art game scene showing a small village at sunset with moving clouds and warm window lights.",
        )
        == "visual"
    )
    assert (
        normalize_modality(
            "auto",
            "Clean mobile dashboard UI for a kids’ reading tracker app, dark mode, big progress ring, cute star icons for rewards.",
        )
        == "visual"
    )


def test_audio_prompts():
    assert (
        normalize_modality(
            "auto",
            "Hi there, welcome to CosmoKids! This is your creative corner where you can read, draw, and explore new stories together.",
        )
        == "audio"
    )
    assert (
        normalize_modality(
            "auto",
            "Great job today! Even five minutes of focused learning moves you forward. Come back any time you’re ready for a new adventure.",
        )
        == "audio"
    )


def test_explicit_modalities():
    assert normalize_modality("video", "Test video prompt") == "video"
    assert normalize_modality("animation", "Test animation prompt") == "animation"
