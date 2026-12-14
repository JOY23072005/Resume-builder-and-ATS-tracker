"""Thin async wrapper around the Gemini API with explicit error types."""

import asyncio
import json
import re

from app.core.config import Settings

AI_TIMEOUT_SECONDS = 25


class AIError(Exception):
    """Base class for AI failures."""


class AIConfigurationError(AIError):
    """The Gemini API key is missing."""


class AITimeoutError(AIError):
    """Gemini did not answer in time."""


class AIProviderError(AIError):
    """Gemini returned an error or an unusable payload."""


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


async def generate_text(prompt: str, settings: Settings, *, json_mode: bool = False) -> str:
    if not settings.gemini_api_key:
        raise AIConfigurationError("GEMINI_API_KEY is not configured")

    from google import genai
    from google.genai import types

    client = genai.Client(api_key=settings.gemini_api_key)
    config = types.GenerateContentConfig(
        response_mime_type="application/json" if json_mode else "text/plain",
        temperature=0.3,
    )

    try:
        response = await asyncio.wait_for(
            client.aio.models.generate_content(
                model=settings.gemini_model,
                contents=prompt,
                config=config,
            ),
            timeout=AI_TIMEOUT_SECONDS,
        )
    except asyncio.TimeoutError as exc:
        raise AITimeoutError("AI request timed out") from exc
    except Exception as exc:
        raise AIProviderError("AI provider request failed") from exc

    text = getattr(response, "text", None)
    if not text:
        raise AIProviderError("AI returned an empty response")
    return text


async def generate_json(prompt: str, settings: Settings) -> dict:
    text = await generate_text(prompt, settings, json_mode=True)
    return _extract_json(text)
