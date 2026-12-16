"""Async Gemini client with ordered model fallback and a Groq fallback provider."""

import asyncio
import json
import re
from collections.abc import Awaitable, Callable

import httpx

from app.core.config import Settings

AI_TIMEOUT_SECONDS = 20


class AIError(Exception):
    """Base class for AI failures."""


class AIConfigurationError(AIError):
    """No AI provider is configured."""


class AITimeoutError(AIError):
    """A provider did not answer in time."""


class AIProviderError(AIError):
    """A provider returned an error or an unusable payload."""


def _extract_json(text: str) -> dict:
    cleaned = text.strip()
    fence = re.match(r"^```(?:json)?\s*(.*?)\s*```$", cleaned, re.DOTALL)
    if fence:
        cleaned = fence.group(1)

    try:
        payload = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        start, end = cleaned.find("{"), cleaned.rfind("}")
        if start == -1 or end <= start:
            raise AIProviderError("AI response was not valid JSON") from exc
        try:
            payload = json.loads(cleaned[start : end + 1])
        except json.JSONDecodeError as nested:
            raise AIProviderError("AI response was not valid JSON") from nested

    if not isinstance(payload, dict):
        raise AIProviderError("AI response must be a JSON object")
    return payload


async def _call_gemini(
    prompt: str,
    model: str,
    settings: Settings,
    *,
    config: dict | None = None,
    json_mode: bool = False,
) -> str:
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=settings.gemini_api_key)
    options = dict(config or {})
    options.setdefault("temperature", 0.2)
    if "response_mime_type" not in options:
        options["response_mime_type"] = "application/json" if json_mode else "text/plain"

    try:
        response = await asyncio.wait_for(
            client.aio.models.generate_content(
                model=model,
                contents=prompt,
                config=types.GenerateContentConfig(**options),
            ),
            timeout=AI_TIMEOUT_SECONDS,
        )
    except asyncio.TimeoutError as exc:
        raise AITimeoutError(f"Gemini ({model}) timed out") from exc
    except Exception as exc:
        raise AIProviderError(f"Gemini ({model}) request failed") from exc

    text = getattr(response, "text", None)
    if not text:
        raise AIProviderError(f"Gemini ({model}) returned an empty response")
    return text


async def _call_groq(
    prompt: str,
    settings: Settings,
    *,
    config: dict | None = None,
    json_mode: bool = False,
) -> str:
    content = prompt
    if config and config.get("response_json_schema"):
        content += (
            "\n\nReturn a JSON object matching this schema:\n"
            + json.dumps(config["response_json_schema"], ensure_ascii=False)
        )

    payload = {
        "model": settings.groq_model,
        "messages": [{"role": "user", "content": content}],
        "temperature": 0.2,
    }
    if config or json_mode:
        payload["response_format"] = {"type": "json_object"}

    try:
        async with httpx.AsyncClient(timeout=AI_TIMEOUT_SECONDS) as http:
            response = await http.post(
                f"{settings.groq_base_url.rstrip('/')}/chat/completions",
                headers={"Authorization": f"Bearer {settings.groq_api_key}"},
                json=payload,
            )
            response.raise_for_status()
            data = response.json()
    except httpx.TimeoutException as exc:
        raise AITimeoutError("Groq request timed out") from exc
    except Exception as exc:
        raise AIProviderError("Groq request failed") from exc

    try:
        text = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise AIProviderError("Groq returned an unusable response") from exc

    if not text:
        raise AIProviderError("Groq returned an empty response")
    return text


async def _with_fallback(
    prompt: str,
    settings: Settings,
    *,
    config: dict | None,
    json_mode: bool,
    parse: Callable[[str], object],
) -> object:
    last_error: AIError | None = None
    attempted = False

    if settings.gemini_api_key:
        for model in settings.gemini_models:
            attempted = True
            try:
                text = await _call_gemini(
                    prompt, model, settings, config=config, json_mode=json_mode
                )
                return parse(text)
            except AIError as exc:
                last_error = exc

    if settings.groq_api_key:
        attempted = True
        try:
            text = await _call_groq(
                prompt, settings, config=config, json_mode=json_mode
            )
            return parse(text)
        except AIError as exc:
            last_error = exc

    if not attempted:
        raise AIConfigurationError(
            "GEMINI_API_KEY (or GROQ_API_KEY) is not configured"
        )
    raise last_error or AIProviderError("AI request failed")


async def generate_text(
    prompt: str,
    settings: Settings,
    *,
    json_mode: bool = False,
    config: dict | None = None,
) -> str:
    result = await _with_fallback(
        prompt,
        settings,
        config=config,
        json_mode=json_mode,
        parse=lambda text: text,
    )
    return str(result)


async def generate_json(
    prompt: str,
    settings: Settings,
    *,
    config: dict | None = None,
) -> dict:
    result = await _with_fallback(
        prompt,
        settings,
        config=config,
        json_mode=True,
        parse=_extract_json,
    )
    return result if isinstance(result, dict) else {}


# Kept for callers that want the raw callable type in tests.
ProviderCall = Callable[..., Awaitable[str]]
