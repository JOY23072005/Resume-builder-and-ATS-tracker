import pymupdf
import pytest

from app import prompts
from app.core.rate_limit import SlidingWindowRateLimiter
from app.services import auth_service
from app.services.ai import client as ai_client

RESUME_PAYLOAD = {
    "title": "AI Resume",
    "template": "classic",
    "density": "comfortable",
    "basics": {
        "name": "Jane Doe",
        "email": "jane@example.com",
        "summary": "Passionate developer who built APIs.",
    },
    "experience": [
        {"position": "Engineer", "company": "Acme", "points": ["Responsible for building APIs"]}
    ],
    "skills": ["Python", "FastAPI"],
    "education": [{"college": "State University", "degree": "B.Tech in Computer Science"}],
    "section_order": [{"id": "experience", "visible": True}],
}


@pytest.fixture(autouse=True)
def fixed_otp(monkeypatch):
    monkeypatch.setattr(auth_service, "generate_otp", lambda: "123456")


def _login(client, email="ai@example.com"):
    client.post(
        "/auth/signup",
        json={"name": "AI User", "email": email, "password": "secret123"},
    )
    client.post("/auth/send-verification-otp", json={"email": email})
    client.post("/auth/verify-email", json={"email": email, "otp": "123456"})
    client.post("/auth/login", json={"email": email, "password": "secret123"})


def _resume(client):
    resume = client.post("/resume", json={"title": "AI Resume"}).json()["resume"]
    assert client.put(f"/resume/{resume['id']}", json=RESUME_PAYLOAD).status_code == 200
    return resume


def test_ai_endpoints_require_configuration(client):
    _login(client)
    resume = _resume(client)

    response = client.post("/ai/review", json={"resume_id": resume["id"], "text": "jd"})
    assert response.status_code == 503
    assert response.json() == {"success": False, "message": "AI service is not configured"}


def test_ai_endpoints_are_rate_limited(client, app):
    _login(client)
    resume = _resume(client)
    app.state.ai_rate_limiter = SlidingWindowRateLimiter(max_requests=1, window_seconds=60)

    first = client.post("/ai/review", json={"resume_id": resume["id"], "text": "jd"})
    assert first.status_code == 503

    second = client.post("/ai/review", json={"resume_id": resume["id"], "text": "jd"})
    assert second.status_code == 429
    assert second.json() == {
        "success": False,
        "message": "Too many AI requests. Please try again shortly.",
    }


def test_ai_endpoints_require_auth(client):
    assert client.post("/ai/review", json={"resume_id": "x", "text": "jd"}).status_code == 401
    assert client.post("/ai/parse-jd", json={"text": "jd"}).status_code == 401


def test_resume_review(client, monkeypatch):
    _login(client)
    resume = _resume(client)
    calls = []
    jd_text = (
        "Senior Engineer role at Acme. Must know Python, FastAPI and Kubernetes. "
        "Bachelor's degree required. Docker is a plus."
    )

    async def fake_json(prompt, settings, *, config=None):
        calls.append({"prompt": prompt, "config": config})
        if len(calls) == 1:
            return {
                "title": "Senior Engineer",
                "company": "Acme",
                "requirements": ["Python", "FastAPI", "Kubernetes"],
                "required_skills": ["Python", "FastAPI", "Kubernetes"],
                "preferred_skills": ["Docker"],
                "education": "bachelor",
            }
        return {
            "fixes": [
                {
                    "id": "basics.summary",
                    "suggestion": "Developer who built APIs.",
                },
                {
                    "id": "experience[0].points[0]",
                    "suggestion": "Built APIs",
                },
                {
                    "id": "experience[9].points[0]",
                    "suggestion": "Unknown target should be ignored",
                },
            ]
        }

    monkeypatch.setattr(ai_client, "generate_json", fake_json)
    draft = {
        **RESUME_PAYLOAD,
        "basics": {
            "name": "Jane Doe",
            "email": "jane@example.com",
            "summary": "Passionate developer who built APIs.",
        },
    }
    response = client.post(
        "/ai/review",
        json={
            "resume_id": resume["id"],
            "text": jd_text,
            "resume": draft,
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["score"] == 58
    assert body["potential_score"] == 64
    assert body["ceiling"] == 64
    assert body["job_title"]["matched"] is True
    assert body["job_title"]["expected"] == "Senior Engineer"
    assert body["education"]["matched"] is True
    assert body["education"]["current"] == "B.Tech in Computer Science, State University"
    assert body["skills"]["matched_keywords"] == ["Python", "FastAPI"]
    assert body["skills"]["missing_keywords"] == ["Kubernetes", "Docker"]

    # Code scores and validates rewrites; unknown targets are dropped and fixes
    # are ordered by measured boost.
    assert [fix["id"] for fix in body["fixes"]] == [
        "experience[0].points[0]",
        "basics.summary",
    ]
    bullet_fix, summary_fix = body["fixes"]
    assert bullet_fix["original"] == "Responsible for building APIs"
    assert bullet_fix["suggestion"] == "Built APIs"
    assert bullet_fix["boost"] == 4
    assert bullet_fix["section"] == "experience"
    assert bullet_fix["field"] == "points"
    assert summary_fix["original"] == "Passionate developer who built APIs."
    assert summary_fix["boost"] == 2

    assert calls[0]["config"] is prompts.JD_CONFIG
    assert calls[1]["config"] is prompts.REVIEW_CONFIG
    assert "experience[0].points[0]" in calls[1]["prompt"]


def test_ai_endpoints_reject_foreign_resume(client, monkeypatch):
    _login(client, email="owner@example.com")
    resume = _resume(client)
    client.post("/auth/logout")

    _login(client, email="intruder@example.com")
    response = client.post("/ai/review", json={"resume_id": resume["id"], "text": "jd"})
    assert response.status_code == 404


def test_ai_provider_errors_are_mapped(client, monkeypatch):
    _login(client)
    resume = _resume(client)

    async def fake_json(prompt, settings, *, config=None):
        raise ai_client.AIProviderError("AI provider request failed")

    monkeypatch.setattr(ai_client, "generate_json", fake_json)
    response = client.post("/ai/review", json={"resume_id": resume["id"], "text": "jd"})
    assert response.status_code == 502
    assert response.json()["message"] == "AI provider request failed"


def test_parse_job_description(client, monkeypatch):
    _login(client)

    async def fake_json(prompt, settings, *, config=None):
        assert config is prompts.JD_CONFIG
        return {
            "title": "Backend Engineer",
            "company": "Acme",
            "requirements": ["Python", "Postgres"],
            "required_skills": ["Python", "FastAPI"],
            "preferred_skills": ["Postgres"],
            "education": "bachelor",
        }

    monkeypatch.setattr(ai_client, "generate_json", fake_json)
    response = client.post(
        "/ai/parse-jd",
        json={"text": "Backend role at Acme. Python, FastAPI and Postgres. Bachelor's degree."},
    )
    assert response.status_code == 200
    description = response.json()["jobDescription"]
    assert description["title"] == "Backend Engineer"
    assert description["requirements"] == ["Python", "Postgres"]
    assert description["required_skills"] == ["Python", "FastAPI"]
    assert description["preferred_skills"] == ["Postgres"]
    assert description["education"] == "bachelor"


def test_parse_resume_upload(client):
    _login(client)

    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((72, 72), "JANE DOE", fontsize=12)
    page.insert_text((72, 90), "SKILLS", fontsize=12)
    page.insert_text((72, 108), "Python, FastAPI", fontsize=11)
    pdf_bytes = doc.tobytes()
    doc.close()

    response = client.post(
        "/ai/parse-resume",
        files={"file": ("resume.pdf", pdf_bytes, "application/pdf")},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["format"] == "pdf"
    assert "JANE DOE" in body["parsedDocument"]["text"]
    assert any(section["title"] == "skills" for section in body["parsedDocument"]["sections"])


def test_parse_resume_rejects_unsupported_file(client):
    _login(client)
    response = client.post(
        "/ai/parse-resume",
        files={"file": ("resume.txt", b"plain text", "text/plain")},
    )
    assert response.status_code == 400
    assert response.json()["message"] == "Unsupported file type."


def test_parse_resume_requires_auth(client):
    response = client.post(
        "/ai/parse-resume",
        files={"file": ("resume.pdf", b"%PDF-1.4", "application/pdf")},
    )
    assert response.status_code == 401
