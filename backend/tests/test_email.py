import pytest
from aiosmtplib.errors import SMTPAuthenticationError, SMTPServerDisconnected

from app.core.config import Settings
from app.services import email_service


def make_settings(**overrides) -> Settings:
    values = {"_env_file": None, "email_user": None, "email_pass": None}
    values.update(overrides)
    return Settings(**values)


async def test_send_email_skips_when_smtp_is_not_configured(monkeypatch):
    async def unexpected(*args, **kwargs):
        raise AssertionError("SMTP should not be contacted when unconfigured")

    monkeypatch.setattr(email_service.aiosmtplib, "send", unexpected)
    await email_service.send_email(
        "to@example.com", "Subject", "<p>Hi</p>", make_settings()
    )


async def test_send_email_uses_configured_transport(monkeypatch):
    captured: dict = {}

    async def fake_send(message, **kwargs):
        captured["message"] = message
        captured["kwargs"] = kwargs

    monkeypatch.setattr(email_service.aiosmtplib, "send", fake_send)
    settings = make_settings(
        email_user="sender@example.com",
        email_pass="app-password",
        smtp_host="smtp.example.com",
        smtp_port=465,
    )

    await email_service.send_email(
        "to@example.com", "Subject", "<p>Hi</p>", settings
    )

    assert captured["kwargs"]["hostname"] == "smtp.example.com"
    assert captured["kwargs"]["port"] == 465
    assert captured["kwargs"]["use_tls"] is True
    assert captured["kwargs"]["start_tls"] is False
    assert captured["kwargs"]["timeout"] == email_service.SMTP_TIMEOUT_SECONDS
    assert captured["message"]["To"] == "to@example.com"
    assert captured["message"]["Subject"] == "Subject"


async def test_send_email_wraps_smtp_disconnects(monkeypatch):
    async def fail(*args, **kwargs):
        raise SMTPServerDisconnected("Unexpected EOF received")

    monkeypatch.setattr(email_service.aiosmtplib, "send", fail)
    settings = make_settings(
        email_user="sender@example.com", email_pass="app-password"
    )

    with pytest.raises(email_service.EmailDeliveryError):
        await email_service.send_email(
            "to@example.com", "Subject", "<p>Hi</p>", settings
        )


async def test_send_email_wraps_authentication_failures(monkeypatch):
    async def fail(*args, **kwargs):
        raise SMTPAuthenticationError(
            535, b"5.7.8 Username and Password not accepted"
        )

    monkeypatch.setattr(email_service.aiosmtplib, "send", fail)
    settings = make_settings(
        email_user="sender@example.com", email_pass="bad-app-password"
    )

    with pytest.raises(email_service.EmailDeliveryError):
        await email_service.send_email(
            "to@example.com", "Subject", "<p>Hi</p>", settings
        )
