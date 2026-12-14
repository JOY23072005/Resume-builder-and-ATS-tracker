from datetime import datetime

import pytest

from app.services import auth_service, resume_service

CREDENTIALS = {"email": "owner@example.com", "password": "secret123"}


def authenticate(client, email="owner@example.com"):
    client.post(
        "/auth/signup",
        json={"name": "Owner", "email": email, "password": "secret123"},
    )
    client.post("/auth/send-verification-otp", json={"email": email})
    client.post("/auth/verify-email", json={"email": email, "otp": "123456"})
    response = client.post("/auth/login", json={"email": email, "password": "secret123"})
    assert response.status_code == 200
    return response


@pytest.fixture(autouse=True)
def fixed_otp(monkeypatch):
    monkeypatch.setattr(auth_service, "generate_otp", lambda: "123456")


def create_resume(client, title=None):
    response = client.post("/resume", json={"title": title} if title else {})
    assert response.status_code == 201
    return response.json()["resume"]


def test_create_and_list_resumes(client):
    authenticate(client)

    first = create_resume(client)
    assert first["title"] == "Resume 1"
    assert first["slug"].startswith("resume-1-")

    second = create_resume(client)
    assert second["title"] == "Resume 2"

    named = create_resume(client, "Backend Engineer")
    assert named["title"] == "Backend Engineer"
    assert named["slug"].startswith("backend-engineer-")

    listing = client.get("/resume")
    assert listing.status_code == 200
    assert len(listing.json()["resumes"]) == 3


def test_get_update_and_delete_resume(client):
    authenticate(client)
    resume = create_resume(client)

    detail = client.get(f"/resume/{resume['id']}")
    assert detail.status_code == 200
    assert detail.json()["resume"]["basics"] == {}

    payload = {
        "title": "Updated Title",
        "template": "modern",
        "density": "compact",
        "basics": {"name": "Jane Doe", "email": "jane@example.com"},
        "education": [{"degree": "B.Tech", "college": "IIT"}],
        "experience": [{"position": "Engineer", "company": "Acme", "points": ["Shipped"]}],
        "projects": [{"title": "Resume Builder"}],
        "skills": ["Python", "FastAPI"],
        "achievements": [{"title": "Winner"}],
        "section_order": [{"id": "experience", "visible": True}],
    }
    update = client.put(f"/resume/{resume['id']}", json=payload)
    assert update.status_code == 200

    detail = client.get(f"/resume/{resume['id']}").json()["resume"]
    assert detail["title"] == "Updated Title"
    assert detail["template"] == "modern"
    assert detail["basics"]["name"] == "Jane Doe"
    assert detail["skills"] == ["Python", "FastAPI"]

    assert client.delete(f"/resume/{resume['id']}").status_code == 200
    assert client.get(f"/resume/{resume['id']}").status_code == 404
    assert client.get("/resume").json()["resumes"] == []


def test_new_resume_uses_default_section_order(client):
    authenticate(client)
    resume = create_resume(client)

    detail = client.get(f"/resume/{resume['id']}").json()["resume"]
    assert detail["section_order"] == [
        {"id": "experience", "visible": True},
        {"id": "projects", "visible": True},
        {"id": "education", "visible": True},
        {"id": "skills", "visible": True},
        {"id": "achievements", "visible": True},
    ]


def test_content_only_update_bumps_updated_at(client, monkeypatch):
    authenticate(client)
    resume = create_resume(client)
    before = client.get("/resume").json()["resumes"][0]["updated_at"]

    monkeypatch.setattr(
        resume_service, "utcnow", lambda: datetime(2099, 1, 2, 3, 4, 5)
    )
    response = client.put(
        f"/resume/{resume['id']}",
        json={
            "title": resume["title"],
            "template": "classic",
            "density": "comfortable",
            "basics": {"name": "Changed"},
        },
    )
    assert response.status_code == 200

    after = client.get("/resume").json()["resumes"][0]["updated_at"]
    assert after != before
    assert after.startswith("2099-01-02T03:04:05")


def test_public_resume_toggle(client):
    authenticate(client)
    resume = create_resume(client)
    client.put(
        f"/resume/{resume['id']}",
        json={
            "title": resume["title"],
            "template": "classic",
            "density": "comfortable",
            "basics": {"name": "Public Person"},
        },
    )

    assert client.get(f"/resume/r/{resume['slug']}").status_code == 404

    toggled = client.patch(f"/resume/{resume['id']}/public", json={"is_public": True})
    assert toggled.status_code == 200

    public = client.get(f"/resume/r/{resume['slug']}")
    assert public.status_code == 200
    assert public.json()["resume"]["basics"]["name"] == "Public Person"


def test_foreign_user_cannot_access_resume(app, client):
    authenticate(client)
    resume = create_resume(client)
    client.post("/auth/logout")

    authenticate(client, email="intruder@example.com")

    assert client.get(f"/resume/{resume['id']}").status_code == 404
    assert client.put(f"/resume/{resume['id']}", json={"title": "Hijacked"}).status_code == 404
    assert client.patch(f"/resume/{resume['id']}/public", json={"is_public": True}).status_code == 404
    assert client.delete(f"/resume/{resume['id']}").status_code == 404


def test_resume_routes_require_auth(client):
    assert client.get("/resume").status_code == 401
    assert client.post("/resume", json={}).status_code == 401


def test_invalid_resume_id_returns_error_envelope(client):
    authenticate(client)
    response = client.get("/resume/not-a-uuid")
    assert response.status_code == 422
    assert response.json()["success"] is False
    assert "message" in response.json()
