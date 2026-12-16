import pytest

from app.services import google_service


def _patch_verify(monkeypatch, payload=None, captured=None):
    payload = payload or {
        "sub": "google-123",
        "email": "user@example.com",
        "name": "Google User",
        "picture": "https://example.com/pic.png",
    }
    captured = captured if captured is not None else {}

    def fake_verify(credential, request, audience, clock_skew_in_seconds=0):
        captured["credential"] = credential
        captured["audience"] = audience
        captured["clock_skew_in_seconds"] = clock_skew_in_seconds
        return payload

    monkeypatch.setattr(google_service.id_token, "verify_oauth2_token", fake_verify)
    return captured


def test_verify_google_credential_tolerates_clock_drift(monkeypatch):
    captured = _patch_verify(monkeypatch)

    profile = google_service.verify_google_credential("token", "client-id")

    assert profile.email == "user@example.com"
    assert profile.sub == "google-123"
    assert profile.name == "Google User"
    assert profile.picture == "https://example.com/pic.png"
    assert captured["audience"] == "client-id"
    # A few seconds of clock drift must never reject an otherwise valid token.
    assert captured["clock_skew_in_seconds"] >= 30


def test_verify_google_credential_accepts_explicit_skew(monkeypatch):
    captured = _patch_verify(monkeypatch)

    google_service.verify_google_credential("token", "client-id", clock_skew_in_seconds=5)

    assert captured["clock_skew_in_seconds"] == 5


def test_verify_google_credential_requires_client_id():
    with pytest.raises(ValueError, match="GOOGLE_CLIENT_ID"):
        google_service.verify_google_credential("token", None)


def test_verify_google_credential_requires_email(monkeypatch):
    _patch_verify(monkeypatch, payload={"sub": "google-123"})

    with pytest.raises(ValueError, match="does not contain an email"):
        google_service.verify_google_credential("token", "client-id")


def test_google_auth_clock_check_accepts_small_future_iat():
    """The real library check that rejected the live login ("Token used too early")."""
    import time

    from google.auth import exceptions, jwt

    now = int(time.time())
    claims = {"iat": now + 2, "exp": now + 3600}

    # Zero tolerance is what broke sign-in on a machine that is seconds behind.
    with pytest.raises(exceptions.InvalidValue, match="Token used too early"):
        jwt._verify_iat_and_exp(claims, clock_skew_in_seconds=0)

    # The allowance we now pass accepts it.
    jwt._verify_iat_and_exp(
        claims, clock_skew_in_seconds=google_service.DEFAULT_CLOCK_SKEW_SECONDS
    )
