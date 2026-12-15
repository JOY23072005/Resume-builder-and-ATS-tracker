import pytest

from app.services import auth_service, email_service


@pytest.fixture
def fixed_otp(monkeypatch):
    monkeypatch.setattr(auth_service, "generate_otp", lambda: "123456")
    return "123456"


def _signup(client, email="user@example.com", password="secret123"):
    return client.post(
        "/auth/signup",
        json={"name": "Test User", "email": email, "password": password},
    )


def _verify(client, email="user@example.com", otp="123456"):
    return client.post("/auth/verify-email", json={"email": email, "otp": otp})


def test_signup_requires_all_fields(client):
    response = client.post("/auth/signup", json={"email": "a@b.com"})
    assert response.status_code == 422
    body = response.json()
    assert body["success"] is False
    assert "message" in body


def _fail_email(*args, **kwargs):
    raise email_service.EmailDeliveryError("SMTP unavailable")


def test_verification_otp_email_failure_returns_502_and_discards_otp(
    client, fixed_otp, monkeypatch
):
    _signup(client)
    monkeypatch.setattr(email_service, "send_email", _fail_email)

    response = client.post(
        "/auth/send-verification-otp", json={"email": "user@example.com"}
    )
    assert response.status_code == 502
    assert response.json() == {
        "success": False,
        "message": "Unable to send email right now. Please try again later.",
    }

    # The undelivered OTP must not be left behind for verification.
    assert _verify(client).status_code == 400


def test_forgot_password_email_failure_returns_502_and_discards_otp(
    client, fixed_otp, monkeypatch
):
    _signup(client)
    monkeypatch.setattr(email_service, "send_email", _fail_email)

    response = client.post(
        "/auth/forgot-password", json={"email": "user@example.com"}
    )
    assert response.status_code == 502
    assert response.json() == {
        "success": False,
        "message": "Unable to send email right now. Please try again later.",
    }

    verify = client.post(
        "/auth/verify-reset-otp",
        json={"email": "user@example.com", "otp": "123456"},
    )
    assert verify.status_code == 400


def test_signup_and_duplicate(client):
    response = _signup(client)
    assert response.status_code == 201
    assert response.json()["user"]["email"] == "user@example.com"

    duplicate = _signup(client)
    assert duplicate.status_code == 409
    assert duplicate.json()["message"] == "User already exists"


def test_login_requires_verified_email(client, fixed_otp):
    _signup(client)

    login = client.post(
        "/auth/login", json={"email": "user@example.com", "password": "secret123"}
    )
    assert login.status_code == 403
    assert login.json()["message"] == "Please verify your email first"

    assert client.post("/auth/send-verification-otp", json={"email": "user@example.com"}).status_code == 200
    assert _verify(client).status_code == 200

    login = client.post(
        "/auth/login", json={"email": "user@example.com", "password": "secret123"}
    )
    assert login.status_code == 200
    assert login.json()["user"]["name"] == "Test User"

    me = client.get("/user/me")
    assert me.status_code == 200
    assert me.json()["user"]["email"] == "user@example.com"


def test_login_rejects_bad_password(client, fixed_otp):
    _signup(client)
    client.post("/auth/send-verification-otp", json={"email": "user@example.com"})
    _verify(client)

    response = client.post(
        "/auth/login", json={"email": "user@example.com", "password": "wrong"}
    )
    assert response.status_code == 401
    assert response.json()["message"] == "Invalid credentials"


def test_verify_email_rejects_invalid_otp(client, fixed_otp):
    _signup(client)
    response = _verify(client, otp="000000")
    assert response.status_code == 400
    assert response.json()["message"] == "Invalid OTP"


def test_password_reset_flow(client, fixed_otp):
    _signup(client)
    client.post("/auth/send-verification-otp", json={"email": "user@example.com"})
    _verify(client)

    assert client.post("/auth/forgot-password", json={"email": "user@example.com"}).status_code == 200
    assert (
        client.post(
            "/auth/verify-reset-otp", json={"email": "user@example.com", "otp": "123456"}
        ).status_code
        == 200
    )

    reset = client.post(
        "/auth/reset-password",
        json={"email": "user@example.com", "otp": "123456", "newPassword": "new-secret"},
    )
    assert reset.status_code == 200

    assert (
        client.post(
            "/auth/login", json={"email": "user@example.com", "password": "secret123"}
        ).status_code
        == 401
    )
    assert (
        client.post(
            "/auth/login", json={"email": "user@example.com", "password": "new-secret"}
        ).status_code
        == 200
    )


def test_protected_route_requires_cookie(client):
    assert client.get("/user/me").status_code == 401

    token = client.cookies.get("jwt")
    assert token in (None, "")


def test_logout_clears_cookie(client, fixed_otp):
    _signup(client)
    client.post("/auth/send-verification-otp", json={"email": "user@example.com"})
    _verify(client)
    client.post("/auth/login", json={"email": "user@example.com", "password": "secret123"})
    assert client.get("/user/me").status_code == 200

    logout = client.post("/auth/logout")
    assert logout.status_code == 200
    assert logout.json()["message"] == "Logout successful"
    assert client.get("/user/me").status_code == 401


def test_google_login_failure_returns_envelope(client, monkeypatch):
    def boom(*args, **kwargs):
        raise ValueError("bad token")

    monkeypatch.setattr(auth_service.google_service, "verify_google_credential", boom)
    response = client.post("/auth/google", json={"credential": "nope"})
    assert response.status_code == 401
    assert response.json() == {
        "success": False,
        "message": "Google sign-in could not be verified",
    }


def _fake_google_profile(**overrides):
    from app.services.google_service import GoogleProfile

    data = {
        "sub": "google-123",
        "email": "google.user@example.com",
        "name": "Google User",
        "picture": "https://example.com/avatar.png",
    }
    data.update(overrides)
    return GoogleProfile(**data)


def test_google_login_creates_verified_user_and_sets_cookie(client, monkeypatch):
    monkeypatch.setattr(
        auth_service.google_service,
        "verify_google_credential",
        lambda credential, client_id: _fake_google_profile(),
    )

    response = client.post("/auth/google", json={"credential": "good"})

    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["user"]["email"] == "google.user@example.com"
    assert "jwt" in response.cookies

    me = client.get("/user/me")
    assert me.status_code == 200
    assert me.json()["user"]["email"] == "google.user@example.com"


def test_google_login_links_existing_email_account(client, fixed_otp, monkeypatch):
    _signup(client, email="linked@example.com")
    _verify(client, email="linked@example.com")
    client.post("/auth/logout")

    monkeypatch.setattr(
        auth_service.google_service,
        "verify_google_credential",
        lambda credential, client_id: _fake_google_profile(email="linked@example.com"),
    )

    response = client.post("/auth/google", json={"credential": "good"})

    assert response.status_code == 200
    assert response.json()["user"]["email"] == "linked@example.com"
    assert client.get("/user/me").status_code == 200
