"""Email delivery through Gmail SMTP (aiosmtplib)."""

import asyncio
import logging
from email.message import EmailMessage

import aiosmtplib

from app.core.config import Settings

logger = logging.getLogger(__name__)

SMTP_TIMEOUT_SECONDS = 10


class EmailDeliveryError(RuntimeError):
    """Raised when the SMTP server rejects or drops a message."""


async def send_email(to: str, subject: str, html: str, settings: Settings) -> None:
    """Send an HTML email. When SMTP is not configured, log and skip (dev)."""
    if not settings.email_user or not settings.email_pass:
        logger.warning("SMTP not configured; skipping email to %s (%s)", to, subject)
        return

    message = EmailMessage()
    message["From"] = settings.email_from or settings.email_user
    message["To"] = to
    message["Subject"] = subject
    message.set_content(html, subtype="html")

    use_tls = settings.smtp_port == 465
    try:
        await aiosmtplib.send(
            message,
            hostname=settings.smtp_host,
            port=settings.smtp_port,
            username=settings.email_user,
            password=settings.email_pass,
            use_tls=use_tls,
            start_tls=not use_tls,
            timeout=SMTP_TIMEOUT_SECONDS,
        )
    except (aiosmtplib.errors.SMTPException, OSError, asyncio.TimeoutError) as exc:
        # Never log credentials; the exception text only describes the SMTP state.
        logger.error("SMTP delivery failed (%s): %s", type(exc).__name__, exc)
        raise EmailDeliveryError("Unable to send email right now") from exc
