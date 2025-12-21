"""Provider helpers for generic image/audio generation plus stub fallback."""

from __future__ import annotations

import base64
import logging
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional

import httpx
import requests
from PIL import Image, ImageDraw, ImageFont
from pydantic import BaseModel

logger = logging.getLogger("prompt_orchestrator.providers")
API_TIMEOUT = int(os.getenv("PO_API_TIMEOUT", "60"))


@dataclass
class ProviderConfig:
    image_api_key: Optional[str] = None
    image_endpoint: Optional[str] = None
    audio_api_key: Optional[str] = None
    audio_endpoint: Optional[str] = None


class ImageProviderConfig(BaseModel):
    api_key: Optional[str] = None
    endpoint: Optional[str] = None
    timeout: float = 60.0


def load_image_provider_config_from_env() -> ImageProviderConfig:
    api_key = os.getenv("IMAGE_API_KEY") or os.getenv("OPENAI_API_KEY")
    endpoint = os.getenv("IMAGE_AI_ENDPOINT") or os.getenv("IMAGE_API_ENDPOINT") or os.getenv("IMAGE_ENDPOINT")
    api_key = api_key.strip() if api_key and api_key.strip() else None
    endpoint = endpoint.strip() if endpoint and endpoint.strip() else None
    timeout = float(os.getenv("IMAGE_API_TIMEOUT", os.getenv("PO_API_TIMEOUT", "60")))
    return ImageProviderConfig(api_key=api_key, endpoint=endpoint, timeout=timeout)


def generate_stub_image(prompt: str, job_id: str, target_dir: Path) -> Path:
    target_dir.mkdir(parents=True, exist_ok=True)
    out_path = target_dir / "preview.png"
    image = Image.new("RGB", (768, 768), color="#3a86ff")
    draw = ImageDraw.Draw(image)
    try:
        font = ImageFont.truetype("Arial", 16)
    except Exception:
        font = ImageFont.load_default()
    draw.text((12, 12), prompt[:200], fill="white", font=font)
    image.save(out_path)
    return out_path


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


def _build_auth_headers(api_key: str) -> Dict[str, str]:
    header_name = os.getenv("AUDIO_AUTH_HEADER", "Authorization").strip() or "Authorization"
    scheme = os.getenv("AUDIO_AUTH_SCHEME", "Bearer").strip()
    if header_name.lower() == "authorization":
        value = f"{scheme} {api_key}".strip() if scheme else api_key
        return {"Authorization": value}
    return {header_name: api_key}


async def render_image(prompt: str, job_id: str, target_dir: Path, dry_run: bool = False) -> Path:
    config = load_image_provider_config_from_env()
    if dry_run or not config.api_key or not config.endpoint:
        return generate_stub_image(prompt, job_id, target_dir)
    endpoint = config.endpoint
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {config.api_key}"}
    payload: Dict[str, object] = {"prompt": prompt, "n": 1, "size": "1024x1024"}

    target_dir.mkdir(parents=True, exist_ok=True)
    out_path = target_dir / "preview.png"

    try:
        async with httpx.AsyncClient(timeout=config.timeout) as client:
            response = await client.post(endpoint, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
            image_bytes = None

            if isinstance(data, dict):
                items = data.get("data")
                if isinstance(items, list) and items:
                    first = items[0]
                    if isinstance(first, dict):
                        b64_value = first.get("b64_json")
                        url_value = first.get("url")
                        if b64_value:
                            image_bytes = base64.b64decode(b64_value)
                        elif url_value:
                            download = await client.get(url_value)
                            download.raise_for_status()
                            image_bytes = download.content

            if not image_bytes:
                raise ValueError("Image provider response missing data[0].b64_json or data[0].url")

            out_path.write_bytes(image_bytes)
            return out_path
    except Exception as exc:  # noqa: BLE001
        logger.warning("Image provider failed (%s); falling back to stub.", exc)
        _write_error(target_dir, f"Image provider failed: {exc}")
        return generate_stub_image(prompt, job_id, target_dir)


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
        headers.update(_build_auth_headers(api_key))
        payload: Dict[str, object] = {"text": prompt}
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
