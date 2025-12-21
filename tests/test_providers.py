from __future__ import annotations

import base64
import sys
from pathlib import Path

import anyio
import httpx

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from prompt_orchestrator import providers  # type: ignore  # noqa: E402


class FakeResponse:
    def __init__(self, json_data=None, content=b"", status_code=200):
        self._json_data = json_data
        self.content = content
        self.status_code = status_code

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            request = httpx.Request("POST", "https://example.com")
            response = httpx.Response(self.status_code, request=request)
            raise httpx.HTTPStatusError("error", request=request, response=response)

    def json(self):
        if self._json_data is None:
            raise ValueError("No JSON")
        return self._json_data


def test_render_image_stub(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.delenv("IMAGE_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("IMAGE_AI_ENDPOINT", raising=False)

    output = anyio.run(providers.render_image, "Stub prompt", "job-1", tmp_path)
    assert output.exists()
    assert output.name == "preview.png"
    assert output.stat().st_size > 0


def test_render_image_stub_no_keys_no_network(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.delenv("IMAGE_API_KEY", raising=False)
    monkeypatch.setenv("OPENAI_API_KEY", "legacy-key")
    monkeypatch.delenv("IMAGE_AI_ENDPOINT", raising=False)

    class BoomClient:
        def __init__(self, *args, **kwargs):
            raise AssertionError("HTTP client should not be created in stub mode")

    monkeypatch.setattr(providers.httpx, "AsyncClient", BoomClient)

    output = anyio.run(providers.render_image, "Stub prompt", "job-stub", tmp_path)
    assert output.exists()
    assert output.name == "preview.png"


def test_render_image_b64_json(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("IMAGE_API_KEY", "demo-key")
    monkeypatch.setenv("IMAGE_AI_ENDPOINT", "https://example.com/v1/images/generations")

    payload = {"data": [{"b64_json": base64.b64encode(b"fakepng").decode("utf-8")}]} 

    class FakeClient:
        def __init__(self, *args, **kwargs):
            self._post = FakeResponse(json_data=payload)

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return False

        async def post(self, url, headers=None, json=None):
            return self._post

        async def get(self, url):
            raise AssertionError("Unexpected GET")

    monkeypatch.setattr(providers.httpx, "AsyncClient", FakeClient)

    output = anyio.run(providers.render_image, "Real prompt", "job-2", tmp_path)
    assert output.exists()
    assert output.read_bytes() == b"fakepng"


def test_render_image_url(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("IMAGE_API_KEY", "demo-key")
    monkeypatch.setenv("IMAGE_AI_ENDPOINT", "https://example.com/v1/images/generations")

    payload = {"data": [{"url": "https://example.com/image.png"}]}

    class FakeClient:
        def __init__(self, *args, **kwargs):
            self._post = FakeResponse(json_data=payload)
            self._get = FakeResponse(content=b"downloaded")

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return False

        async def post(self, url, headers=None, json=None):
            return self._post

        async def get(self, url):
            return self._get

    monkeypatch.setattr(providers.httpx, "AsyncClient", FakeClient)

    output = anyio.run(providers.render_image, "Real prompt", "job-3", tmp_path)
    assert output.exists()
    assert output.read_bytes() == b"downloaded"
