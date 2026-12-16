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


def test_gemini_models_are_parsed_from_comma_separated_env():
    settings = make_settings(gemini_model="gemini-a, gemini-b ,")
    assert settings.gemini_models == ["gemini-a", "gemini-b"]
    assert make_settings(gemini_model="  ").gemini_models == ["gemini-2.0-flash"]


async def test_gemini_models_are_tried_in_order(monkeypatch):
    tried = []

    async def fake_gemini(prompt, model, settings, *, config=None, json_mode=False):
        tried.append(model)
        if model == "bad":
            raise ai_client.AITimeoutError("timed out")
        return '{"ok": true}'

    monkeypatch.setattr(ai_client, "_call_gemini", fake_gemini)
    data = await ai_client.generate_json(
        "prompt", make_settings(gemini_model="bad, good")
    )

    assert tried == ["bad", "good"]
    assert data == {"ok": True}


async def test_groq_is_used_after_all_gemini_models_fail(monkeypatch):
    tried = []

    async def fake_gemini(prompt, model, settings, *, config=None, json_mode=False):
        tried.append(model)
        raise ai_client.AIProviderError(f"{model} failed")

    async def fake_groq(prompt, settings, *, config=None, json_mode=False):
        assert config is None
        assert json_mode is True
        tried.append(f"groq:{settings.groq_model}")
        return '{"fallback": true}'

    monkeypatch.setattr(ai_client, "_call_gemini", fake_gemini)
    monkeypatch.setattr(ai_client, "_call_groq", fake_groq)
    data = await ai_client.generate_json(
        "prompt",
        make_settings(
            gemini_api_key="key",
            gemini_model="first, second",
            groq_api_key="groq-key",
            groq_model="groq-model",
        ),
    )

    assert tried == ["first", "second", "groq:groq-model"]
    assert data == {"fallback": True}


async def test_groq_works_without_gemini_key(monkeypatch):
    async def fake_groq(prompt, settings, *, config=None, json_mode=False):
        return "plain answer"

    monkeypatch.setattr(ai_client, "_call_groq", fake_groq)
    text = await ai_client.generate_text(
        "prompt", make_settings(gemini_api_key=None, groq_api_key="groq-key")
    )
    assert text == "plain answer"


async def test_groq_http_fallback_uses_openai_compatible_endpoint(monkeypatch):
    captured = {}

    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return {"choices": [{"message": {"content": '{"ok": true}'}}]}

    class FakeAsyncClient:
        def __init__(self, timeout=None):
            captured["timeout"] = timeout

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

        async def post(self, url, headers=None, json=None):
            captured.update(url=url, headers=headers, json=json)
            return FakeResponse()

    monkeypatch.setattr(ai_client.httpx, "AsyncClient", FakeAsyncClient)
    text = await ai_client._call_groq(
        "prompt",
        make_settings(
            groq_api_key="groq-key",
            groq_model="groq-model",
            groq_base_url="https://api.groq.com/openai/v1/",
        ),
        config={"response_json_schema": {"type": "object"}},
        json_mode=True,
    )

    assert text == '{"ok": true}'
    assert captured["url"] == "https://api.groq.com/openai/v1/chat/completions"
    assert captured["headers"] == {"Authorization": "Bearer groq-key"}
    assert captured["json"]["model"] == "groq-model"
    assert captured["json"]["response_format"] == {"type": "json_object"}
    assert '"type": "object"' in captured["json"]["messages"][0]["content"]
