"""Lightweight prompt classifier used by the Prompt Orchestrator."""

from __future__ import annotations

from typing import Dict, Iterable, Tuple

MODALITY_KEYWORDS: Dict[str, Tuple[str, ...]] = {
    # Primary buckets
    "visual": ("image", "sprite", "texture", "render", "visual", "illustration", "concept art"),
    "audio": ("sound", "audio", "sfx", "sound effect", "soundscape", "voiceover"),
    # Extra buckets kept for manual overrides / future heuristics
    "animation": ("animation", "animatic", "frame", "timeline", "loop", "rig", "pose"),
    "video": ("video", "footage", "clip", "sequence", "shot", "camera", "storyboard"),
}

ROUTE_BY_MODALITY: Dict[str, str] = {
    "visual": "image_orchestrator",
    "audio": "audio_processing",
    "animation": "animation_processing",
    "video": "video_processing",
    "auto": "default",
}

# Derived to keep classifier extensible.
SUPPORTED_MODALITIES: Tuple[str, ...] = ("auto",) + tuple(MODALITY_KEYWORDS.keys())


def classify_prompt(text: str, *, keywords: Dict[str, Iterable[str]] | None = None) -> str:
    """Return modality based on keyword hits; fallback to 'auto' when uncertain."""
    search_space = keywords or MODALITY_KEYWORDS
    lowered = text.lower()
    scores = {modality: 0 for modality in search_space}
    for modality, modality_keywords in search_space.items():
        for keyword in modality_keywords:
            if keyword in lowered:
                scores[modality] += 1
    best_modality, best_score = max(scores.items(), key=lambda item: item[1])
    return best_modality if best_score else "auto"


def route_for_modality(modality: str) -> str:
    """Map modality to a worker queue name."""
    normalized = modality.lower()
    return ROUTE_BY_MODALITY.get(normalized, ROUTE_BY_MODALITY["auto"])
