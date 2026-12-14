"""Verify SMTP credentials without printing any secrets.

Usage (from the backend directory):

    .venv\\Scripts\\python.exe scripts\\check_smtp.py

Exit code 0 means the login succeeded, 1 means it failed. Gmail requires a
16-character App Password (with 2-Step Verification enabled); a normal account
password is rejected with ``535 5.7.8 Username and Password not accepted``.
"""

from __future__ import annotations

import asyncio
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import aiosmtplib  # noqa: E402

from app.core.config import get_settings  # noqa: E402


async def main() -> int:
    settings = get_settings()
    print(
        f"host={settings.smtp_host} port={settings.smtp_port} "
        f"user_configured={bool(settings.email_user)} "
        f"pass_configured={bool(settings.email_pass)}"
    )

    if not settings.email_user or not settings.email_pass:
        print("SMTP is not configured (EMAIL_USER / EMAIL_PASS are empty).")
        return 1

    use_tls = settings.smtp_port == 465
    client = aiosmtplib.SMTP(
        hostname=settings.smtp_host,
        port=settings.smtp_port,
        use_tls=use_tls,
        start_tls=not use_tls,
        timeout=10,
    )

    try:
        await client.connect()
        await client.ehlo()
        # Use AUTH LOGIN directly. aiosmtplib's generic login() tries AUTH PLAIN
        # first, and Gmail may close the connection after that rejected attempt,
        # which hides the real 535 authentication error.
        response = await client.auth_login(settings.email_user, settings.email_pass)
        print(f"login_ok code={response.code} message={response.message!r}")
        return 0
    except aiosmtplib.errors.SMTPAuthenticationError as exc:
        print(f"auth_failed code={exc.code} message={exc.message!r}")
        print(
            "Hint: create a Gmail App Password at "
            "https://myaccount.google.com/apppasswords (2-Step Verification "
            "must be enabled) and set EMAIL_PASS to it."
        )
        return 1
    except aiosmtplib.errors.SMTPException as exc:
        print(f"smtp_failed {type(exc).__name__}: {exc}")
        return 1
    except (OSError, asyncio.TimeoutError) as exc:
        print(f"network_failed {type(exc).__name__}: {exc}")
        return 1
    finally:
        try:
            await client.quit()
        except Exception:
            pass


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
