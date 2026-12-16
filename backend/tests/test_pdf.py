import time

import pymupdf
import pytest

from app.api.routes import resume as resume_routes
from app.services import auth_service
from app.services.pdf.templates import render_resume_html

RESUME_PAYLOAD = {
    "title": "Jane Doe Resume",
    "template": "classic",
    "density": "comfortable",
    "basics": {
        "name": "Jane Doe",
        "email": "jane@example.com",
        "phone": "+1 555 0100",
        "links": [{"label": "GitHub", "url": "github.com/janedoe"}],
        "summary": "Backend engineer focused on reliable APIs.",
    },
    "education": [
        {
            "degree": "B.Tech Computer Science",
            "college": "IIT Delhi",
            "startDate": "2018-08-01",
            "endDate": "2022-05-01",
            "scoreType": "CGPA",
            "score": "9.1",
        }
    ],
    "experience": [
        {
            "position": "Software Engineer",
            "company": "Acme Corp",
            "startDate": "2022-06-01",
            "endDate": "",
            "points": ["Built FastAPI services", "Reduced PDF latency by 40%"],
        }
    ],
    "projects": [
        {
            "title": "Resume Builder",
            "techStack": "React, FastAPI",
            "startDate": "2024-01-01",
            "endDate": "",
            "points": ["HTML to PDF export pipeline"],
        }
    ],
    "skills": ["Python", "FastAPI", "PostgreSQL"],
    "achievements": [{"title": "Employee of the Year"}],
    "section_order": [
        {"id": "experience", "visible": True},
        {"id": "projects", "visible": False},
        {"id": "education", "visible": True},
        {"id": "skills", "visible": True},
        {"id": "achievements", "visible": True},
    ],
}


@pytest.fixture(autouse=True)
def fixed_otp(monkeypatch):
    monkeypatch.setattr(auth_service, "generate_otp", lambda: "123456")


def _login(client):
    email = "pdf@example.com"
    client.post(
        "/auth/signup",
        json={"name": "PDF Owner", "email": email, "password": "secret123"},
    )
    client.post("/auth/send-verification-otp", json={"email": email})
    client.post("/auth/verify-email", json={"email": email, "otp": "123456"})
    client.post("/auth/login", json={"email": email, "password": "secret123"})


def _create_resume(client, **overrides):
    resume = client.post("/resume", json={"title": "Jane Doe Resume"}).json()["resume"]
    payload = {**RESUME_PAYLOAD, **overrides}
    response = client.put(f"/resume/{resume['id']}", json=payload)
    assert response.status_code == 200
    return resume


def _pdf_text(response) -> str:
    doc = pymupdf.open(stream=response.content, filetype="pdf")
    try:
        return "\n".join(page.get_text() for page in doc)
    finally:
        doc.close()


def test_export_classic_returns_pdf_stream(client):
    _login(client)
    resume = _create_resume(client)

    response = client.post(f"/resume/{resume['id']}/export")
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert response.content.startswith(b"%PDF-")
    assert "Jane_Doe_Resume.pdf" in response.headers["content-disposition"]
    assert response.headers["cache-control"] == "private, no-store"

    text = _pdf_text(response)
    assert "Jane Doe" in text
    assert "Software Engineer - Acme Corp" in text
    assert "Built FastAPI services" in text
    assert "Python, FastAPI, PostgreSQL" in text
    assert "Employee of the Year" in text
    # Hidden section must not be rendered.
    assert "Resume Builder" not in text


def test_export_modern_template(client):
    _login(client)
    resume = _create_resume(client, template="modern", density="compact")

    response = client.post(f"/resume/{resume['id']}/export")
    assert response.status_code == 200
    assert response.content.startswith(b"%PDF-")

    text = _pdf_text(response)
    assert "Jane Doe" in text
    assert "CONTACT" in text.upper()
    assert "FastAPI" in text
    assert "Acme Corp" in text


def test_export_renders_minimal_template(client):
    _login(client)
    resume = _create_resume(client, template="minimal", density="comfortable")

    response = client.post(f"/resume/{resume['id']}/export")
    assert response.status_code == 200
    assert response.content.startswith(b"%PDF-")

    text = _pdf_text(response)
    assert "Jane Doe" in text
    assert "Acme Corp" in text


def test_export_uses_the_saved_accent(client):
    _login(client)
    resume = _create_resume(client, accent="teal")

    detail = client.get(f"/resume/{resume['id']}").json()["resume"]
    assert detail["accent"] == "teal"

    html = render_resume_html(detail)
    assert "#0f766e" in html


def test_export_normalizes_an_unknown_accent(client):
    _login(client)
    resume = _create_resume(client, accent="neon")

    detail = client.get(f"/resume/{resume['id']}").json()["resume"]
    assert detail["accent"] == "blue"


def test_export_requires_ownership(client):
    _login(client)
    resume = _create_resume(client)
    client.post("/auth/logout")

    assert client.post(f"/resume/{resume['id']}/export").status_code == 401

    email = "other@example.com"
    client.post(
        "/auth/signup",
        json={"name": "Other", "email": email, "password": "secret123"},
    )
    client.post("/auth/send-verification-otp", json={"email": email})
    client.post("/auth/verify-email", json={"email": email, "otp": "123456"})
    client.post("/auth/login", json={"email": email, "password": "secret123"})

    response = client.post(f"/resume/{resume['id']}/export")
    assert response.status_code == 404
    assert response.json() == {"success": False, "message": "Resume not found"}


def test_export_does_not_expose_legacy_job_or_download_routes(client):
    _login(client)
    assert client.get("/job/abc").status_code == 404
    assert client.get("/resume/download/abc").status_code == 404


def test_export_timeout_returns_504(client, app, monkeypatch):
    _login(client)
    resume = _create_resume(client)

    def slow_render(*args, **kwargs):
        time.sleep(0.2)
        return b"%PDF-1.4"

    monkeypatch.setattr(resume_routes, "render_resume_pdf", slow_render)
    app.state.settings.pdf_timeout_ms = 10

    response = client.post(f"/resume/{resume['id']}/export")
    assert response.status_code == 504
    assert response.json() == {"success": False, "message": "PDF rendering timed out"}


def test_empty_resume_still_renders(client):
    _login(client)
    resume = client.post("/resume", json={"title": "Blank"}).json()["resume"]

    response = client.post(f"/resume/{resume['id']}/export")
    assert response.status_code == 200
    assert response.content.startswith(b"%PDF-")
