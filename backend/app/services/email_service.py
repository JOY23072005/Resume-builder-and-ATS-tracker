"""Email delivery through the Brevo transactional API."""

import logging
from typing import Any

import httpx

from app.core.config import Settings

logger = logging.getLogger(__name__)

EMAIL_TIMEOUT_SECONDS = 10


class EmailDeliveryError(RuntimeError):
    """Raised when the email provider rejects or drops a message."""


def _client() -> httpx.AsyncClient:
    return httpx.AsyncClient(timeout=EMAIL_TIMEOUT_SECONDS)


def _provider_error(response: httpx.Response) -> str:
    try:
        payload: Any = response.json()
    except ValueError:
        return response.text[:200]
    if isinstance(payload, dict):
        message = payload.get("message") or payload.get("error")
        code = payload.get("code")
        if message:
            return f"{code}: {message}" if code else str(message)
    return response.text[:200]


async def send_email(to: str, subject: str, html: str, settings: Settings) -> None:
    """Send an HTML email through Brevo. When not configured, log and skip (dev)."""
    if not settings.brevo_api_key or not settings.email_from:
        logger.warning(
            "Brevo not configured (BREVO_API_KEY/EMAIL_FROM); skipping email to %s (%s)",
            to,
            subject,
        )
        return

    payload = {
        "sender": {
            "name": settings.email_from_name,
            "email": settings.email_from,
        },
        "to": [{"email": to}],
        "subject": subject,
        "htmlContent": html,
    }
    headers = {
        "api-key": settings.brevo_api_key,
        "accept": "application/json",
        "content-type": "application/json",
    }

    try:
        async with _client() as client:
            response = await client.post(
                settings.brevo_api_url, json=payload, headers=headers
            )
    except httpx.HTTPError as exc:
        # Never log the API key or request headers.
        logger.error("Brevo request failed (%s): %s", type(exc).__name__, exc)
        raise EmailDeliveryError("Unable to send email right now") from exc

    if response.is_error:
        logger.error(
            "Brevo rejected the email (%s): %s",
            response.status_code,
            _provider_error(response),
        )
        raise EmailDeliveryError("Unable to send email right now")
