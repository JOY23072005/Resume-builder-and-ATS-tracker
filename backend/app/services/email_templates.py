"""Branded transactional emails for RAI (Resume Builder AI).

The HTML intentionally uses table-based layout and inline styles so it renders
consistently in Gmail, Outlook and Apple Mail. Colors mirror the web app:
warm paper, deep teal ink and a lime signature accent.
"""

from __future__ import annotations

import html
from dataclasses import dataclass

PAPER = "#F5F2E8"
CARD = "#FFFFFF"
INK = "#10241E"
TEAL = "#0E5D4E"
TEAL_DARK = "#0B3F36"
LIME = "#D8F26B"
MUTED = "#5C6A63"
LINE = "#E4DECF"
SOFT = "#F8F6EF"

BRAND = "RAI"
BRAND_TAGLINE = "Resume Builder AI"


@dataclass(frozen=True, slots=True)
class EmailContent:
    subject: str
    html: str
    text: str


def _otp_boxes(code: str) -> str:
    boxes = []
    for char in code[:8]:
        boxes.append(
            '<td style="padding:0 4px;">'
            f'<div style="width:46px;height:56px;line-height:56px;text-align:center;'
            f'background:{SOFT};border:1px solid {LINE};border-radius:12px;'
            f'font-family:Consolas,Menlo,monospace;font-size:26px;font-weight:700;'
            f'color:{INK};">{html.escape(char)}</div>'
            "</td>"
        )
    return (
        '<table role="presentation" cellpadding="0" cellspacing="0" border="0" '
        'style="margin:0 auto;"><tr>' + "".join(boxes) + "</tr></table>"
    )


def _layout(
    *,
    preheader: str,
    eyebrow: str,
    heading: str,
    emphasis: str,
    intro: str,
    code: str,
    note: str,
    footer_note: str,
    cta_url: str,
    cta_label: str,
) -> str:
    """Render the shared email shell.

    ``heading`` and ``emphasis`` are joined into one display line; emphasis is
    rendered in the brand's serif italic voice.
    """
    safe_heading = html.escape(heading)
    safe_emphasis = html.escape(emphasis)
    safe_intro = html.escape(intro)
    safe_note = html.escape(note)
    safe_footer = html.escape(footer_note)

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light only">
<title>{html.escape(BRAND)}</title>
</head>
<body style="margin:0;padding:0;background:{PAPER};">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;color:transparent;">
  {html.escape(preheader)}
</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"
       style="background:{PAPER};padding:32px 12px;">
  <tr>
    <td align="center">
      <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"
             style="max-width:600px;">

        <!-- Brand bar -->
        <tr>
          <td style="padding:0 8px 18px 8px;">
            <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
              <tr>
                <td>
                  <table role="presentation" cellpadding="0" cellspacing="0" border="0">
                    <tr>
                      <td style="width:36px;height:36px;background:{TEAL_DARK};border-radius:11px;
                                 text-align:center;vertical-align:middle;">
                        <span style="color:{LIME};font-size:17px;font-weight:800;
                                     font-family:Segoe UI,Arial,sans-serif;">&#10022;</span>
                      </td>
                      <td style="padding-left:10px;font-family:Segoe UI,Arial,sans-serif;">
                        <div style="font-size:16px;font-weight:800;letter-spacing:2px;color:{INK};">
                          {BRAND}
                        </div>
                        <div style="font-size:10px;letter-spacing:2.4px;text-transform:uppercase;
                                    color:{MUTED};">
                          {BRAND_TAGLINE}
                        </div>
                      </td>
                    </tr>
                  </table>
                </td>
                <td align="right" style="font-family:Segoe UI,Arial,sans-serif;font-size:11px;
                                         letter-spacing:1.6px;text-transform:uppercase;color:{MUTED};">
                  Secure message
                </td>
              </tr>
            </table>
          </td>
        </tr>

        <!-- Card -->
        <tr>
          <td style="background:{CARD};border:1px solid {LINE};border-radius:24px;
                     overflow:hidden;box-shadow:0 24px 60px rgba(16,36,30,0.10);">

            <!-- Hero -->
            <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"
                   style="background:{TEAL_DARK};">
              <tr>
                <td style="padding:34px 38px 34px 38px;">
                  <div style="font-family:Segoe UI,Arial,sans-serif;font-size:10px;
                              letter-spacing:2.4px;text-transform:uppercase;color:{LIME};
                              font-weight:700;">
                    {html.escape(eyebrow)}
                  </div>
                  <h1 style="margin:14px 0 12px 0;font-family:Georgia,'Times New Roman',serif;
                             font-size:32px;line-height:1.15;font-weight:700;color:#FFFFFF;">
                    {safe_heading}
                    <span style="font-style:italic;color:{LIME};">{safe_emphasis}</span>
                  </h1>
                  <p style="margin:0;font-family:Segoe UI,Arial,sans-serif;font-size:14px;
                            line-height:1.65;color:#C9D8D2;">
                    {safe_intro}
                  </p>
                </td>
              </tr>
            </table>

            <!-- Body -->
            <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
              <tr>
                <td style="padding:34px 38px 8px 38px;text-align:center;">
                  <div style="font-family:Segoe UI,Arial,sans-serif;font-size:11px;
                              letter-spacing:2px;text-transform:uppercase;color:{MUTED};
                              font-weight:700;padding-bottom:16px;">
                    Your one-time code
                  </div>
                  {_otp_boxes(code)}
                  <p style="margin:18px 0 0 0;font-family:Segoe UI,Arial,sans-serif;
                            font-size:13px;line-height:1.6;color:{MUTED};">
                    {safe_note}
                  </p>
                </td>
              </tr>

              <tr>
                <td align="center" style="padding:26px 38px 10px 38px;">
                  <a href="{html.escape(cta_url, quote=True)}"
                     style="display:inline-block;background:{LIME};color:{TEAL_DARK};
                            font-family:Segoe UI,Arial,sans-serif;font-size:14px;
                            font-weight:700;text-decoration:none;padding:14px 26px;
                            border-radius:999px;">
                    {html.escape(cta_label)}
                  </a>
                </td>
              </tr>

              <tr>
                <td style="padding:18px 38px 34px 38px;">
                  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"
                         style="background:{SOFT};border:1px solid {LINE};border-radius:14px;">
                    <tr>
                      <td style="padding:16px 18px;font-family:Segoe UI,Arial,sans-serif;
                                 font-size:12px;line-height:1.65;color:{MUTED};">
                        <strong style="color:{INK};">Security note.</strong>
                        {safe_footer}
                      </td>
                    </tr>
                  </table>
                </td>
              </tr>
            </table>

            <!-- Footer -->
            <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"
                   style="background:{SOFT};border-top:1px solid {LINE};">
              <tr>
                <td style="padding:22px 38px;font-family:Segoe UI,Arial,sans-serif;
                           font-size:11px;line-height:1.7;color:{MUTED};">
                  <strong style="color:{INK};">{BRAND}</strong> &middot; {BRAND_TAGLINE}<br>
                  AI resumes, ATS scoring and live job matches, in one calm workspace.
                </td>
              </tr>
            </table>
          </td>
        </tr>

        <tr>
          <td style="padding:18px 12px 0 12px;text-align:center;font-family:Segoe UI,Arial,sans-serif;
                     font-size:11px;line-height:1.6;color:{MUTED};">
            You are receiving this transactional email because an account action was requested.
          </td>
        </tr>
      </table>
    </td>
  </tr>
</table>
</body>
</html>"""


def verification_email(
    *,
    name: str,
    code: str,
    expires_in_minutes: int,
    client_url: str,
) -> EmailContent:
    first_name = (name or "there").strip().split(" ")[0]
    subject = f"Your RAI verification code: {code}"
    text = (
        f"RAI - {BRAND_TAGLINE}\n\n"
        f"Hi {first_name},\n\n"
        f"Your email verification code is {code}.\n"
        f"It expires in {expires_in_minutes} minutes.\n\n"
        f"Verify your email: {client_url.rstrip('/')}/verify-email\n\n"
        "If you didn't create a RAI account, ignore this email.\n"
    )
    html_body = _layout(
        preheader=f"Your verification code is {code} and expires in {expires_in_minutes} minutes.",
        eyebrow="Email verification",
        heading="Your code,",
        emphasis="your next move.",
        intro=(
            f"Hi {first_name} — enter this code to confirm your email and unlock "
            "AI resume scoring, tailored rewrites and live job matches."
        ),
        code=code,
        note=f"This code expires in {expires_in_minutes} minutes and can only be used once.",
        footer_note=(
            "RAI will never ask you to share this code. If you didn't request it, "
            "you can ignore this email and your account stays safe."
        ),
        cta_url=f"{client_url.rstrip('/')}/verify-email",
        cta_label="Verify my email",
    )
    return EmailContent(subject=subject, html=html_body, text=text)


def password_reset_email(
    *,
    name: str,
    code: str,
    expires_in_minutes: int,
    client_url: str,
) -> EmailContent:
    first_name = (name or "there").strip().split(" ")[0]
    subject = "Reset your RAI password"
    text = (
        f"RAI - {BRAND_TAGLINE}\n\n"
        f"Hi {first_name},\n\n"
        f"Your password reset code is {code}.\n"
        f"It expires in {expires_in_minutes} minutes.\n\n"
        f"Reset your password: {client_url.rstrip('/')}/forgot-password\n\n"
        "If you didn't request a reset, no action is needed.\n"
    )
    html_body = _layout(
        preheader=f"Use code {code} to reset your RAI password. It expires soon.",
        eyebrow="Password reset",
        heading="A fresh start,",
        emphasis="securely.",
        intro=(
            f"Hi {first_name} — we received a request to reset your password. "
            "Enter the code below on the reset page to choose a new one."
        ),
        code=code,
        note=f"This reset code expires in {expires_in_minutes} minutes.",
        footer_note=(
            "If you didn't request a password reset, you can ignore this email. "
            "Your current password will stay unchanged."
        ),
        cta_url=f"{client_url.rstrip('/')}/forgot-password",
        cta_label="Reset my password",
    )
    return EmailContent(subject=subject, html=html_body, text=text)


def test_email(*, name: str, client_url: str) -> EmailContent:
    """Used by ``scripts/check_email.py --send`` to verify delivery."""
    text = (
        f"RAI - {BRAND_TAGLINE}\n\n"
        "Your Brevo + RAI email setup is working.\n\n"
        f"Open RAI: {client_url}\n"
    )
    html_body = _layout(
        preheader="Your RAI email configuration is working.",
        eyebrow="Delivery check",
        heading="Everything is",
        emphasis="connected.",
        intro=(
            f"Hi {name} - this is a live test email from RAI. Brevo accepted the "
            "message, the sender is verified and delivery is working end to end."
        ),
        code="OK",
        note="No action needed. You can close this email.",
        footer_note=(
            "This message was triggered manually from scripts/check_email.py. "
            "No one else received it."
        ),
        cta_url=client_url,
        cta_label="Open RAI",
    )
    return EmailContent(
        subject="RAI email check: you're all set",
        html=html_body,
        text=text,
    )
