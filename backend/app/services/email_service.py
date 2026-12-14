"""Email delivery through the Brevo transactional API."""

import hashlib
import logging
import time
from typing import Any
from urllib.parse import urlsplit

import httpx

from app.core.config import Settings

logger = logging.getLogger(__name__)

EMAIL_TIMEOUT_SECONDS = 10
SENDER_CACHE_SECONDS = 300
_sender_cache: dict[str, tuple[float, frozenset[str], frozenset[str]]] = {}


class EmailDeliveryError(RuntimeError):
    """Raised when the email provider rejects or drops a message."""


def _client() -> httpx.AsyncClient:
    return httpx.AsyncClient(timeout=EMAIL_TIMEOUT_SECONDS)


def _headers(settings: Settings) -> dict[str, str]:
    return {
        "api-key": settings.brevo_api_key or "",
        "accept": "application/json",
    }


def _cache_key(settings: Settings) -> str:
    material = f"{settings.brevo_api_key}|{settings.brevo_api_url}"
    return hashlib.sha256(material.encode("utf-8")).hexdigest()


def _api_base(settings: Settings) -> str:
    marker = "/smtp/email"
    if settings.brevo_api_url.endswith(marker):
        return settings.brevo_api_url[: -len(marker)]
    parts = urlsplit(settings.brevo_api_url)
    return f"{parts.scheme}://{parts.netloc}/v3"


def _domain_names(payload: Any) -> frozenset[str]:
    names: set[str] = set()
    if not isinstance(payload, dict):
        return frozenset()
    for item in payload.get("domains", []) or []:
        if isinstance(item, str):
            names.add(item.lower())
        elif isinstance(item, dict):
            for key in ("domain_name", "domain", "name"):
                value = item.get(key)
                if isinstance(value, str) and value:
                    names.add(value.lower())
                    break
    return frozenset(names)


async def _fetch_sender_status(
    settings: Settings, client: httpx.AsyncClient
) -> tuple[frozenset[str], frozenset[str]] | None:
    """Return (active sender emails, authenticated domains), or None."""
    base = _api_base(settings)
    try:
        senders_response = await client.get(
            f"{base}/senders", headers=_headers(settings)
        )
        if senders_response.is_error:
            logger.warning(
                "Brevo sender check failed (%s); skipping sender validation",
                senders_response.status_code,
            )
            return None
        senders_payload = senders_response.json()
        active = frozenset(
            str(item.get("email", "")).lower()
            for item in (senders_payload.get("senders", []) or [])
            if item.get("active") and item.get("email")
        )

        domains_response = await client.get(
            f"{base}/senders/domains", headers=_headers(settings)
        )
        if domains_response.is_error:
            logger.warning(
                "Brevo domain check failed (%s); skipping sender validation",
                domains_response.status_code,
            )
            return None
        domains = _domain_names(domains_response.json())
    except (httpx.HTTPError, ValueError) as exc:
        logger.warning(
            "Brevo sender check failed (%s); skipping sender validation",
            type(exc).__name__,
        )
        return None
    return active, domains


async def fetch_sender_status(
    settings: Settings,
) -> tuple[frozenset[str], frozenset[str]] | None:
    """Public helper for diagnostics: (active senders, authenticated domains)."""
    async with _client() as client:
        return await _fetch_sender_status(settings, client)


async def _sender_is_valid(
    settings: Settings, client: httpx.AsyncClient
) -> bool | None:
    key = _cache_key(settings)
    now = time.monotonic()
    cached = _sender_cache.get(key)
    if cached is not None and now - cached[0] < SENDER_CACHE_SECONDS:
        senders, domains = cached[1], cached[2]
    else:
        status = await _fetch_sender_status(settings, client)
        if status is None:
            return None
        senders, domains = status
        _sender_cache[key] = (now, senders, domains)

    sender = (settings.email_from or "").lower()
    domain = sender.split("@", 1)[1] if "@" in sender else ""
    return sender in senders or (bool(domain) and domain in domains)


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


async def send_email(
    to: str,
    subject: str,
    html: str,
    settings: Settings,
    text: str | None = None,
) -> None:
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
    if text:
        payload["textContent"] = text
    headers = {**_headers(settings), "content-type": "application/json"}

    try:
        async with _client() as client:
            if settings.brevo_validate_sender:
                # Brevo accepts an invalid sender with a 2xx and rejects it later,
                # so verify the sender/domain before claiming the email was sent.
                valid = await _sender_is_valid(settings, client)
                if valid is False:
                    logger.error(
                        "Brevo rejected sender %s: not an active sender and its "
                        "domain is not authenticated",
                        settings.email_from,
                    )
                    raise EmailDeliveryError("Email sender is not verified")

            response = await client.post(
                settings.brevo_api_url, json=payload, headers=headers
            )
    except EmailDeliveryError:
        raise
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
