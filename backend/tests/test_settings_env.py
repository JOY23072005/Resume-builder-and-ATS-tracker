from app.core.config import Settings


def test_env_var_names_are_wired_for_brevo_ai_and_otp(monkeypatch):
    monkeypatch.setenv("ENV", "development")
    monkeypatch.setenv("BREVO_API_KEY", "xkeysib-env-key")
    monkeypatch.setenv("EMAIL_FROM", "sender@example.com")
    monkeypatch.setenv("EMAIL_FROM_NAME", "Env Sender")
    monkeypatch.setenv("BREVO_VALIDATE_SENDER", "false")
    monkeypatch.setenv("GEMINI_API_KEY", "gemini-env-key")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-env-model")
    monkeypatch.setenv("AI_RATE_LIMIT", "9")
    monkeypatch.setenv("AI_RATE_WINDOW_SECONDS", "45")
    monkeypatch.setenv("OTP_EXPIRY_MINUTES", "3")

    settings = Settings(_env_file=None)

    assert settings.brevo_api_key == "xkeysib-env-key"
    assert settings.email_from == "sender@example.com"
    assert settings.email_from_name == "Env Sender"
    assert settings.brevo_api_url == "https://api.brevo.com/v3/smtp/email"
    assert settings.brevo_validate_sender is False
    assert settings.gemini_api_key == "gemini-env-key"
    assert settings.gemini_model == "gemini-env-model"
    assert settings.ai_rate_limit == 9
    assert settings.ai_rate_window_seconds == 45
    assert settings.otp_expiry_minutes == 3


def test_optional_email_settings_have_defaults(monkeypatch):
    monkeypatch.setenv("ENV", "development")
    monkeypatch.delenv("EMAIL_FROM_NAME", raising=False)
    monkeypatch.delenv("BREVO_API_URL", raising=False)

    settings = Settings(_env_file=None)

    assert settings.email_from_name == "RAI Resume Builder"
    assert settings.brevo_api_url == "https://api.brevo.com/v3/smtp/email"
