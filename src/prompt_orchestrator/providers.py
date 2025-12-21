"""Provider helpers for generic image/audio generation plus stub fallback."""

from __future__ import annotations

import base64
import logging
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional

import requests
from PIL import Image, ImageDraw, ImageFont

logger = logging.getLogger("prompt_orchestrator.providers")
API_TIMEOUT = int(os.getenv("PO_API_TIMEOUT", "60"))


@dataclass
class ProviderConfig:
    image_api_key: Optional[str] = None
    image_endpoint: Optional[str] = None
    audio_api_key: Optional[str] = None
    audio_endpoint: Optional[str] = None


def generate_stub_image(prompt: str, out_path: Path, *, tint: str = "#3a86ff", size: tuple[int, int] = (768, 768)) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    image = Image.new("RGB", size, color=tint)
    draw = ImageDraw.Draw(image)
    try:
        font = ImageFont.truetype("Arial", 16)
    except Exception:
        font = ImageFont.load_default()
    draw.text((12, 12), prompt[:200], fill="white", font=font)
    image.save(out_path)


def generate_stub_audio(prompt: str, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(f"Audio rendering placeholder\nPrompt: {prompt}\nProvider: stub\n", encoding="utf-8")


def _write_error(target_dir: Path, message: str) -> None:
    try:
        target_dir.mkdir(parents=True, exist_ok=True)
        (target_dir / "error.txt").write_text(message, encoding="utf-8")
    except Exception:
        logger.warning("Failed to write error note to %s", target_dir)


def _post_json(endpoint: str, headers: Dict[str, str], payload: Dict[str, object]) -> requests.Response:
    resp = requests.post(endpoint, json=payload, headers=headers, timeout=API_TIMEOUT)
    resp.raise_for_status()
    return resp


def _extract_bytes(resp: requests.Response) -> bytes:
    content_type = resp.headers.get("content-type", "")
    if "application/json" in content_type:
        try:
            data = resp.json()
        except Exception:
            return resp.content
        candidates = [
            data.get("image_base64"),
            data.get("audio_base64"),
            data.get("b64_json"),
        ]
        for item in candidates:
            if item:
                return base64.b64decode(item)
        if isinstance(data, dict) and isinstance(data.get("data"), list) and data["data"]:
            first = data["data"][0]
            for key in ("b64_json", "image_base64", "audio_base64"):
                if key in first:
                    return base64.b64decode(first[key])
            # If only URL is provided, fetch it.
            if "url" in first:
                r = requests.get(first["url"], timeout=API_TIMEOUT)
                r.raise_for_status()
                return r.content
    return resp.content


def _resolve_endpoint(config_value: Optional[str], *env_keys: str) -> Optional[str]:
    candidates = [config_value] + [os.getenv(key) for key in env_keys]
    for value in candidates:
        if value and str(value).strip():
            return str(value).strip()
    return None


def render_image(prompt: str, job_id: str, target_dir: Path, config: ProviderConfig) -> Path:
    out_path = target_dir / "preview.png"
    api_key = config.image_api_key or os.getenv("IMAGE_API_KEY")
    endpoint = _resolve_endpoint(config.image_endpoint, "IMAGE_API_ENDPOINT", "IMAGE_ENDPOINT", "DEFAULT_IMAGE_ENDPOINT")
    if not api_key or not endpoint:
        _write_error(target_dir, "Image provider not configured; falling back to stub.")
        generate_stub_image(prompt, out_path)
        return out_path
    try:
        headers = {"Content-Type": "application/json"}
        headers["Authorization"] = f"Bearer {api_key}"

        # Primary attempt: gpt-image-1 (no response_format to avoid 400 on some orgs)
        primary_model = os.getenv("IMAGE_MODEL", "gpt-image-1")
        payload: Dict[str, object] = {
            "model": primary_model,
            "prompt": prompt,
            "size": os.getenv("IMAGE_SIZE", "1024x1024"),
        }
        try:
            resp = _post_json(endpoint, headers, payload)
            content = _extract_bytes(resp)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_bytes(content)
            return out_path
        except requests.HTTPError as exc:
            logger.warning("Primary image request failed (%s). Will try fallback model.", exc)
            # Fallback to DALL-E if available
            fallback_model = os.getenv("IMAGE_MODEL_FALLBACK", "dall-e-3")
            fallback_payload = {
                "model": fallback_model,
                "prompt": prompt,
                "size": os.getenv("IMAGE_SIZE", "1024x1024"),
                "response_format": "b64_json",
            }
            resp = _post_json(endpoint, headers, fallback_payload)
            content = _extract_bytes(resp)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_bytes(content)
            return out_path
    except Exception as exc:  # noqa: BLE001
        logger.warning("Image provider failed (%s); falling back to stub.", exc)
        _write_error(target_dir, f"Image provider failed: {exc}")
        generate_stub_image(prompt, out_path)
        return out_path


def render_audio(prompt: str, job_id: str, target_dir: Path, config: ProviderConfig) -> Path:
    out_path = target_dir / "audio.mp3"
    api_key = config.audio_api_key or os.getenv("AUDIO_API_KEY")
    endpoint = _resolve_endpoint(config.audio_endpoint, "AUDIO_API_ENDPOINT", "AUDIO_ENDPOINT", "DEFAULT_AUDIO_ENDPOINT")
    if not api_key or not endpoint:
        stub_path = out_path.with_suffix(".txt")
        _write_error(target_dir, "Audio provider not configured; falling back to stub.")
        generate_stub_audio(prompt, stub_path)
        return stub_path
    try:
        headers = {"Content-Type": "application/json"}
        payload: Dict[str, object] = {"text": prompt}
        if "elevenlabs.io" in endpoint:
            headers["xi-api-key"] = api_key
        elif "openai.com" in endpoint:
            headers["Authorization"] = f"Bearer {api_key}"
            payload = {"model": os.getenv("AUDIO_MODEL", "gpt-4o-mini-tts"), "input": prompt}
        else:
            headers["Authorization"] = f"Bearer {api_key}"
        resp = _post_json(endpoint, headers, payload)
        content = _extract_bytes(resp)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_bytes(content)
        return out_path
    except Exception as exc:  # noqa: BLE001
        logger.warning("Audio provider failed (%s); falling back to stub.", exc)
        _write_error(target_dir, f"Audio provider failed: {exc}")
        stub_path = out_path.with_suffix(".txt")
        generate_stub_audio(prompt, stub_path)
        return stub_path
