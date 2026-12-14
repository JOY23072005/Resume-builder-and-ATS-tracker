"""Email delivery through Gmail SMTP (aiosmtplib)."""

import logging
from email.message import EmailMessage

import aiosmtplib

from app.core.config import Settings

logger = logging.getLogger(__name__)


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
    await aiosmtplib.send(
        message,
        hostname=settings.smtp_host,
        port=settings.smtp_port,
        username=settings.email_user,
        password=settings.email_pass,
        use_tls=use_tls,
        start_tls=not use_tls,
    )
