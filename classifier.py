"""Prompt modality classifier.

Turns "auto"/unknown modality into explicit "visual" or "audio" based on prompt text.
This module is duplicated under src/prompt_orchestrator/classifier.py for package imports.
"""

from __future__ import annotations

from enum import Enum
from typing import Iterable, Optional


class Modality(str, Enum):
    VISUAL = "visual"
    AUDIO = "audio"
    VIDEO = "video"
    ANIMATION = "animation"


AUDIO_HINTS = (
    "voiceover",
    "voice over",
    "narration",
    "narrator",
    "say this",
    "read this",
    "read the following",
    "line to be spoken",
    "script:",
    "dialogue:",
    "dialog:",
    "monologue:",
    "welcome to",
    "great job today",
    "hi there",
)

VISUAL_HINTS = (
    "pixel-art",
    "pixel art",
    "sprite",
    "sprite sheet",
    "game scene",
    "concept art",
    "illustration",
    "character design",
    "ui design",
    "dashboard ui",
    "mobile ui",
    "app ui",
    "4k",
    "8k",
    "high-res",
    "high resolution",
    "scene",
    "image of",
    "photo of",
    "render of",
    "background",
)


def _contains_any(text: str, hints: Iterable[str]) -> bool:
    return any(hint in text for hint in hints)


def detect_modality(prompt: str) -> str:
    """Heuristic modality detector. Returns 'visual' or 'audio'."""
    text = (prompt or "").strip().lower()
    if not text:
        return Modality.VISUAL.value

    audio_hit = _contains_any(text, AUDIO_HINTS)
    visual_hit = _contains_any(text, VISUAL_HINTS)

    # If only audio hints -> audio
    if audio_hit and not visual_hit:
        return Modality.AUDIO.value
    # If only visual hints -> visual
    if visual_hit and not audio_hit:
        return Modality.VISUAL.value
    # If both, prefer audio when explicit TTS-like cues exist.
    if audio_hit and visual_hit:
        if any(phrase in text for phrase in ("voiceover", "say this", "read this", "read the following", "script:", "dialogue:", "dialog:", "monologue:")):
            return Modality.AUDIO.value
        return Modality.VISUAL.value

    # No hints: apply simple speech heuristic.
    # Short-ish, single sentence, ends with punctuation, contains you/your/we -> likely audio.
    is_short = len(text) < 260
    ends_with_punct = text.endswith((".", "!", "?"))
    contains_pronoun = any(token in text for token in ("you", "your", "we", "welcome", "congrats", "thank you", "hello", "hi "))
    if is_short and ends_with_punct and contains_pronoun:
        return Modality.AUDIO.value

    # Default: visual
    return Modality.VISUAL.value


def normalize_modality(raw_modality: Optional[str], prompt: str) -> str:
    """Normalize to a supported modality, never 'auto'."""
    candidate = (raw_modality or "").strip().lower()
    if candidate in (
        Modality.VISUAL.value,
        Modality.AUDIO.value,
        Modality.VIDEO.value,
        Modality.ANIMATION.value,
    ):
        return candidate
    return detect_modality(prompt)


ROUTE_BY_MODALITY = {
    Modality.VISUAL.value: "image_orchestrator",
    Modality.AUDIO.value: "audio_processing",
    Modality.VIDEO.value: "video_processing",
    Modality.ANIMATION.value: "animation_processing",
    "auto": "default",
}


def route_for_modality(modality: str) -> str:
    """Map modality to a worker queue name."""
    normalized = normalize_modality(modality, "")
    return ROUTE_BY_MODALITY.get(normalized, ROUTE_BY_MODALITY["auto"])


SUPPORTED_MODALITIES = (
    Modality.VISUAL.value,
    Modality.AUDIO.value,
    Modality.VIDEO.value,
    Modality.ANIMATION.value,
)


def classify_prompt(prompt: str) -> str:
    """Return normalized modality for a prompt."""
    return detect_modality(prompt)
