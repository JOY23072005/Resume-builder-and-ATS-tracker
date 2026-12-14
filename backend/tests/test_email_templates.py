import re

from app.services import email_templates


def _plain(html: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))


def test_verification_email_is_branded_and_contains_the_code():
    content = email_templates.verification_email(
        name="Ada Lovelace",
        code="482913",
        expires_in_minutes=10,
        client_url="https://rai.example.com",
    )

    assert content.subject == "Your RAI verification code: 482913"
    assert "482913" in content.html
    assert "RAI" in content.html
    assert "Resume Builder AI" in content.html
    assert "10 minutes" in content.html
    assert "Ada" in content.html
    assert "https://rai.example.com/verify-email" in content.html
    assert "482913" in content.text
    assert "Ada" in content.text
    assert "Verify my email" in content.html
    # The email uses the shared lime/teal palette.
    assert email_templates.LIME in content.html
    assert email_templates.TEAL_DARK in content.html


def test_password_reset_email_uses_reset_copy():
    content = email_templates.password_reset_email(
        name="Grace Hopper",
        code="117711",
        expires_in_minutes=5,
        client_url="http://localhost:5173/",
    )

    assert content.subject == "Reset your RAI password"
    assert "117711" in content.html
    assert "reset your password" in content.html.lower()
    assert "5 minutes" in content.html
    assert "http://localhost:5173/forgot-password" in content.html
    assert "Grace" in content.text
    assert "117711" in content.text


def test_test_email_reports_a_successful_setup():
    content = email_templates.test_email(
        name="Joydeep", client_url="https://rai.example.com"
    )

    assert "all set" in content.subject.lower()
    assert "working" in content.html.lower()
    assert "Joydeep" in content.html
    assert "delivery check" in _plain(content.html).lower()


def test_user_names_are_html_escaped():
    content = email_templates.verification_email(
        name="<script>alert(1)</script>",
        code="000111",
        expires_in_minutes=10,
        client_url="https://rai.example.com",
    )

    assert "<script>alert(1)</script>" not in content.html
    assert "&lt;script&gt;" in content.html


def test_otp_boxes_render_one_box_per_digit():
    content = email_templates.verification_email(
        name="Ada",
        code="123456",
        expires_in_minutes=10,
        client_url="https://rai.example.com",
    )

    boxes = content.html.count("width:46px;height:56px")
    assert boxes == 6
