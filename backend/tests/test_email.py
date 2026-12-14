import json

import httpx
import pytest

from app.core.config import Settings
from app.services import email_service


@pytest.fixture(autouse=True)
def clear_sender_cache():
    email_service._sender_cache.clear()
    yield
    email_service._sender_cache.clear()


def make_settings(**overrides) -> Settings:
    values = {
        "_env_file": None,
        "brevo_api_key": None,
        "email_from": None,
    }
    values.update(overrides)
    return Settings(**values)


def configured_settings(**overrides) -> Settings:
    values = {
        "brevo_api_key": "xkeysib-test-key",
        "email_from": "sender@example.com",
        "email_from_name": "Resume Builder",
        "brevo_api_url": "https://brevo.test/v3/smtp/email",
        # Payload/error tests focus on the send call itself.
        "brevo_validate_sender": False,
    }
    values.update(overrides)
    return make_settings(**values)


def install_client(monkeypatch, handler) -> None:
    def fake_client() -> httpx.AsyncClient:
        return httpx.AsyncClient(transport=httpx.MockTransport(handler), timeout=1)

    monkeypatch.setattr(email_service, "_client", fake_client)


def sender_handler(*, senders, domains, posted):
    def handler(request: httpx.Request) -> httpx.Response:
        if request.method == "GET" and request.url.path.endswith("/senders/domains"):
            return httpx.Response(200, json={"domains": domains})
        if request.method == "GET" and request.url.path.endswith("/senders"):
            return httpx.Response(200, json={"senders": senders})
        posted.append(request)
        return httpx.Response(201, json={"messageId": "<test@brevo>"})

    return handler


async def test_send_email_skips_when_brevo_is_not_configured(monkeypatch):
    def unexpected():
        raise AssertionError("Brevo should not be contacted when unconfigured")

    monkeypatch.setattr(email_service, "_client", unexpected)
    await email_service.send_email(
        "to@example.com", "Subject", "<p>Hi</p>", make_settings()
    )


async def test_send_email_posts_the_brevo_payload(monkeypatch):
    captured: dict = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["url"] = str(request.url)
        captured["api_key"] = request.headers.get("api-key")
        captured["content_type"] = request.headers.get("content-type")
        captured["payload"] = json.loads(request.content)
        return httpx.Response(201, json={"messageId": "<test@brevo>"})

    install_client(monkeypatch, handler)
    await email_service.send_email(
        "to@example.com", "Subject", "<p>Hi</p>", configured_settings()
    )

    assert captured["url"] == "https://brevo.test/v3/smtp/email"
    assert captured["api_key"] == "xkeysib-test-key"
    assert captured["content_type"] == "application/json"
    assert captured["payload"] == {
        "sender": {"name": "Resume Builder", "email": "sender@example.com"},
        "to": [{"email": "to@example.com"}],
        "subject": "Subject",
        "htmlContent": "<p>Hi</p>",
    }


async def test_send_email_accepts_a_verified_sender(monkeypatch):
    posted: list = []
    install_client(
        monkeypatch,
        sender_handler(
            senders=[{"email": "sender@example.com", "active": True}],
            domains=[],
            posted=posted,
        ),
    )

    await email_service.send_email(
        "to@example.com",
        "Subject",
        "<p>Hi</p>",
        configured_settings(brevo_validate_sender=True),
    )

    assert len(posted) == 1


async def test_send_email_accepts_an_authenticated_domain(monkeypatch):
    posted: list = []
    install_client(
        monkeypatch,
        sender_handler(
            senders=[],
            domains=[{"domain_name": "example.com", "authenticated": True}],
            posted=posted,
        ),
    )

    await email_service.send_email(
        "to@example.com",
        "Subject",
        "<p>Hi</p>",
        configured_settings(brevo_validate_sender=True),
    )

    assert len(posted) == 1


async def test_send_email_rejects_an_unverified_sender(monkeypatch):
    posted: list = []
    install_client(
        monkeypatch,
        sender_handler(
            senders=[{"email": "other@example.com", "active": True}],
            domains=[],
            posted=posted,
        ),
    )

    with pytest.raises(email_service.EmailDeliveryError):
        await email_service.send_email(
            "to@example.com",
            "Subject",
            "<p>Hi</p>",
            configured_settings(brevo_validate_sender=True),
        )

    # The message must never be submitted with an invalid sender.
    assert posted == []


async def test_sender_checks_include_the_api_key_header(monkeypatch):
    seen: list[tuple[str, str | None]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        if request.method == "GET":
            seen.append((request.url.path, request.headers.get("api-key")))
            if request.url.path.endswith("/senders/domains"):
                return httpx.Response(200, json={"domains": []})
            return httpx.Response(200, json={"senders": []})
        return httpx.Response(201)

    install_client(monkeypatch, handler)
    with pytest.raises(email_service.EmailDeliveryError):
        await email_service.send_email(
            "to@example.com",
            "Subject",
            "<p>Hi</p>",
            configured_settings(brevo_validate_sender=True),
        )

    assert seen
    assert all(key == "xkeysib-test-key" for _, key in seen)


async def test_send_email_accepts_a_plain_text_alternative(monkeypatch):
    captured: dict = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["payload"] = json.loads(request.content)
        return httpx.Response(201, json={"messageId": "<test@brevo>"})

    install_client(monkeypatch, handler)
    await email_service.send_email(
        "to@example.com",
        "Subject",
        "<p>Hi</p>",
        configured_settings(),
        "Hi",
    )

    assert captured["payload"]["textContent"] == "Hi"


async def test_send_email_wraps_network_errors(monkeypatch):
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("connection refused", request=request)

    install_client(monkeypatch, handler)
    with pytest.raises(email_service.EmailDeliveryError):
        await email_service.send_email(
            "to@example.com", "Subject", "<p>Hi</p>", configured_settings()
        )


async def test_send_email_wraps_provider_rejections(monkeypatch):
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            401, json={"code": "unauthorized", "message": "Key not found"}
        )

    install_client(monkeypatch, handler)
    with pytest.raises(email_service.EmailDeliveryError):
        await email_service.send_email(
            "to@example.com", "Subject", "<p>Hi</p>", configured_settings()
        )


async def test_send_email_never_logs_the_api_key(monkeypatch, caplog):
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            400, json={"code": "invalid_parameter", "message": "Bad sender"}
        )

    install_client(monkeypatch, handler)
    with caplog.at_level("ERROR"):
        with pytest.raises(email_service.EmailDeliveryError):
            await email_service.send_email(
                "to@example.com", "Subject", "<p>Hi</p>", configured_settings()
            )

    assert "xkeysib-test-key" not in caplog.text
    assert "Bad sender" in caplog.text
