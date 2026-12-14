import asyncio

import pytest
from google import genai

from app.core.config import Settings
from app.services.ai import client as ai_client


def make_settings(**overrides) -> Settings:
    values = {
        "_env_file": None,
        "env": "development",
        "gemini_api_key": "test-gemini-key",
    }
    values.update(overrides)
    return Settings(**values)


async def test_generate_text_requires_api_key():
    with pytest.raises(ai_client.AIConfigurationError, match="GEMINI_API_KEY"):
        await ai_client.generate_text("hi", make_settings(gemini_api_key=None))


def test_extract_json_accepts_fenced_and_wrapped_payloads():
    assert ai_client._extract_json('```json\n{"ok": true}\n```') == {"ok": True}
    assert ai_client._extract_json('Sure: {"score": 90} thanks') == {"score": 90}
    with pytest.raises(ai_client.AIProviderError):
        ai_client._extract_json("not json")
    with pytest.raises(ai_client.AIProviderError):
        ai_client._extract_json("[1, 2, 3]")


def _fake_client(monkeypatch, generate_content):
    class FakeModels:
        async def generate_content(self, **kwargs):
            return await generate_content(**kwargs)

    class FakeAio:
        models = FakeModels()

    class FakeClient:
        def __init__(self, api_key: str) -> None:
            self.api_key = api_key
            self.aio = FakeAio()

    monkeypatch.setattr(genai, "Client", FakeClient)


async def test_generate_text_uses_configured_model(monkeypatch):
    calls: dict = {}

    async def fake_generate(**kwargs):
        calls.update(kwargs)

        class Response:
            text = '{"ok": true}'

        return Response()

    _fake_client(monkeypatch, fake_generate)
    text = await ai_client.generate_text(
        "prompt", make_settings(gemini_model="gemini-test-model"), json_mode=True
    )

    assert text == '{"ok": true}'
    assert calls["model"] == "gemini-test-model"
    assert calls["contents"] == "prompt"


async def test_generate_text_maps_timeouts(monkeypatch):
    async def slow_generate(**kwargs):
        await asyncio.sleep(0.1)

    _fake_client(monkeypatch, slow_generate)
    monkeypatch.setattr(ai_client, "AI_TIMEOUT_SECONDS", 0.01)

    with pytest.raises(ai_client.AITimeoutError):
        await ai_client.generate_text("hi", make_settings())


async def test_generate_text_maps_provider_errors(monkeypatch):
    async def failing_generate(**kwargs):
        raise RuntimeError("provider down")

    _fake_client(monkeypatch, failing_generate)

    with pytest.raises(ai_client.AIProviderError):
        await ai_client.generate_text("hi", make_settings())


async def test_generate_text_rejects_empty_response(monkeypatch):
    async def empty_generate(**kwargs):
        class Response:
            text = ""

        return Response()

    _fake_client(monkeypatch, empty_generate)

    with pytest.raises(ai_client.AIProviderError):
        await ai_client.generate_text("hi", make_settings())
