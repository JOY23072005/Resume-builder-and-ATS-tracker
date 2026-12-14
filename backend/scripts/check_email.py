"""Verify the Brevo configuration without printing secrets.

Usage (from the backend directory):

    .venv\\Scripts\\python.exe scripts\\check_email.py          # key + sender check
    .venv\\Scripts\\python.exe scripts\\check_email.py --send   # also send to EMAIL_FROM

The account/sender checks are read-only. ``--send`` sends one transactional email
to ``EMAIL_FROM`` (which must be an active sender or on an authenticated domain).
"""

from __future__ import annotations

import argparse
import asyncio
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import httpx  # noqa: E402

from app.core.config import Settings, get_settings  # noqa: E402
from app.services import email_service, email_templates  # noqa: E402

BREVO_ACCOUNT_URL = "https://api.brevo.com/v3/account"


async def check_account(settings: Settings) -> int:
    if not settings.brevo_api_key:
        print("BREVO_API_KEY is not configured.")
        return 1
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(
                BREVO_ACCOUNT_URL,
                headers={
                    "api-key": settings.brevo_api_key,
                    "accept": "application/json",
                },
            )
    except httpx.HTTPError as exc:
        print(f"network_failed {type(exc).__name__}: {exc}")
        return 1

    if response.is_error:
        print(f"account_check_failed status={response.status_code}")
        try:
            payload = response.json()
        except ValueError:
            payload = None
        if isinstance(payload, dict):
            print(
                f"details code={payload.get('code')!r} "
                f"message={payload.get('message')!r}"
            )
        return 1

    payload = response.json()
    print(
        "account_ok "
        f"email={payload.get('email')!r} "
        f"company={payload.get('companyName')!r} "
        f"plan={payload.get('plan')!r}"
    )
    return 0


async def check_sender(settings: Settings) -> bool | None:
    status = await email_service.fetch_sender_status(settings)
    if status is None:
        print("sender_check_skipped (Brevo sender API unavailable)")
        return None

    senders, domains = status
    print("active_senders:", ", ".join(sorted(senders)) or "(none)")
    print("authenticated_domains:", ", ".join(sorted(domains)) or "(none)")

    sender = (settings.email_from or "").lower()
    domain = sender.split("@", 1)[1] if "@" in sender else ""
    valid = sender in senders or (bool(domain) and domain in domains)
    print(f"email_from={settings.email_from!r} valid={valid}")
    return valid


async def send_test(settings: Settings) -> int:
    if not settings.brevo_api_key or not settings.email_from:
        print("BREVO_API_KEY and EMAIL_FROM must both be configured.")
        return 1
    try:
        content = email_templates.test_email(
            name="there", client_url=settings.client_url
        )
        await email_service.send_email(
            settings.email_from,
            content.subject,
            content.html,
            settings,
            content.text,
        )
    except email_service.EmailDeliveryError as exc:
        print(f"send_failed: {exc}")
        return 1
    print(f"send_ok to={settings.email_from}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Check the Brevo email setup.")
    parser.add_argument(
        "--send",
        action="store_true",
        help="send a test email to EMAIL_FROM after the key/sender checks pass",
    )
    args = parser.parse_args()

    settings = get_settings()
    print(
        f"brevo_api_key_configured={bool(settings.brevo_api_key)} "
        f"email_from_configured={bool(settings.email_from)} "
        f"email_from_name={settings.email_from_name!r}"
    )

    result = asyncio.run(check_account(settings))
    if result != 0:
        return result

    valid = asyncio.run(check_sender(settings))
    if valid is False:
        print(
            "Fix: set EMAIL_FROM to an active sender, verify it in "
            "Brevo -> Senders & IP -> Senders, or authenticate its domain."
        )
        return 1

    if args.send:
        return asyncio.run(send_test(settings))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
