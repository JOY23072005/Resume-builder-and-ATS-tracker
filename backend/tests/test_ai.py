import pymupdf
import pytest

from app.core.rate_limit import SlidingWindowRateLimiter
from app.services import auth_service
from app.services.ai import client as ai_client
from app.services.ai import service as ai_service

RESUME_PAYLOAD = {
    "title": "AI Resume",
    "template": "classic",
    "density": "comfortable",
    "basics": {"name": "Jane Doe", "email": "jane@example.com"},
    "experience": [{"position": "Engineer", "company": "Acme", "points": ["Built APIs"]}],
    "skills": ["Python", "FastAPI"],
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

    response = client.post(
        "/ai/summary", json={"resume_id": resume["id"]}
    )
    assert response.status_code == 503
    assert response.json() == {"success": False, "message": "AI service is not configured"}


def test_ai_endpoints_are_rate_limited(client, app):
    _login(client)
    resume = _resume(client)
    app.state.ai_rate_limiter = SlidingWindowRateLimiter(max_requests=1, window_seconds=60)

    first = client.post("/ai/summary", json={"resume_id": resume["id"]})
    assert first.status_code == 503

    second = client.post("/ai/summary", json={"resume_id": resume["id"]})
    assert second.status_code == 429
    assert second.json() == {
        "success": False,
        "message": "Too many AI requests. Please try again shortly.",
    }


def test_ai_endpoints_require_auth(client):
    assert client.post("/ai/ats-score", json={"resume_id": "x", "text": "jd"}).status_code == 401
    assert client.post("/ai/review", json={"resume_id": "x", "text": "jd"}).status_code == 401
    assert client.post("/ai/parse-jd", json={"text": "jd"}).status_code == 401


def test_ats_score(client, monkeypatch):
    _login(client)
    resume = _resume(client)

    async def fake_json(prompt, settings):
        assert "RESUME" in prompt
        return {
            "score": 140,
            "matched_keywords": ["Python", "FastAPI", ""],
            "missing_keywords": ["Kubernetes"],
            "suggestions": ["Add metrics", "Mention testing"],
        }

    monkeypatch.setattr(ai_client, "generate_json", fake_json)
    response = client.post(
        "/ai/ats-score", json={"resume_id": resume["id"], "text": "Python FastAPI Kubernetes"}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["score"] == 100
    assert body["matched_keywords"] == ["Python", "FastAPI"]
    assert body["missing_keywords"] == ["Kubernetes"]
    assert len(body["suggestions"]) == 2


def test_resume_review(client, monkeypatch):
    _login(client)
    resume = _resume(client)
    prompts_seen = []

    async def fake_json(prompt, settings):
        prompts_seen.append(prompt)
        return {
            "score": 72,
            "summary": "Good match with room to sharpen impact.",
            "job_title": {
                "matched": True,
                "current": "Engineer",
                "expected": "Senior Engineer",
                "note": "Close title match",
            },
            "education": {
                "matched": False,
                "current": "BSc",
                "expected": "MSc preferred",
                "note": "Degree level differs",
            },
            "skills": {
                "matched": True,
                "matched_keywords": ["Python", "FastAPI"],
                "missing_keywords": ["Kubernetes", "Docker"],
            },
            "fixes": [
                {
                    "target": "basics.summary",
                    "suggestion": "Engineer who ships reliable APIs.",
                    "reason": "Tightens the summary",
                    "boost": 3,
                },
                {
                    "target": "experience[0].points[0]",
                    "suggestion": "Built FastAPI services with solid test coverage.",
                    "reason": "Leads with the framework keyword",
                    "boost": 40,
                },
                {
                    "target": "experience[0].points[0]",
                    "suggestion": "Duplicate target should be ignored",
                    "boost": 5,
                },
                {
                    "target": "experience[9].points[0]",
                    "suggestion": "Unknown target should be ignored",
                    "boost": 5,
                },
            ],
        }

    monkeypatch.setattr(ai_client, "generate_json", fake_json)
    draft = {
        **RESUME_PAYLOAD,
        "basics": {"name": "Jane Doe", "summary": "Draft summary from the client"},
    }
    response = client.post(
        "/ai/review",
        json={
            "resume_id": resume["id"],
            "text": "Senior role: Python, FastAPI, Kubernetes",
            "resume": draft,
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["score"] == 72
    assert body["job_title"]["matched"] is True
    assert body["education"]["matched"] is False
    assert body["skills"]["missing_keywords"] == ["Kubernetes", "Docker"]

    # Fixes stay in resume order; duplicates and unknown targets are dropped,
    # originals come from the resume, and boosts are clamped to 1-15.
    assert [fix["id"] for fix in body["fixes"]] == [
        "basics.summary",
        "experience[0].points[0]",
    ]
    summary_fix, bullet_fix = body["fixes"]
    assert summary_fix["original"] == "Draft summary from the client"
    assert summary_fix["boost"] == 3
    assert bullet_fix["original"] == "Built APIs"
    assert bullet_fix["suggestion"] == "Built FastAPI services with solid test coverage."
    assert bullet_fix["boost"] == 15

    assert "experience[0].points[0]" in prompts_seen[0]
    assert "Draft summary from the client" in prompts_seen[0]


@pytest.mark.parametrize("section", ["experience", "projects", "skills"])
def test_suggestions(client, monkeypatch, section):
    _login(client)
    resume = _resume(client)

    async def fake_json(prompt, settings):
        assert section in prompt
        return {"suggestions": ["Rewrote bullet one", "Rewrote bullet two"]}

    monkeypatch.setattr(ai_client, "generate_json", fake_json)
    response = client.post(
        "/ai/suggest",
        json={"resume_id": resume["id"], "section": section, "job_description": "APIs"},
    )
    assert response.status_code == 200
    assert response.json()["section"] == section
    assert len(response.json()["suggestions"]) == 2


def test_summary(client, monkeypatch):
    _login(client)
    resume = _resume(client)

    async def fake_json(prompt, settings):
        return {"summary": "Backend engineer who ships reliable APIs."}

    monkeypatch.setattr(ai_client, "generate_json", fake_json)
    response = client.post("/ai/summary", json={"resume_id": resume["id"]})
    assert response.status_code == 200
    assert response.json()["summary"].startswith("Backend engineer")


def test_ai_endpoints_reject_foreign_resume(client, monkeypatch):
    _login(client, email="owner@example.com")
    resume = _resume(client)
    client.post("/auth/logout")

    _login(client, email="intruder@example.com")
    response = client.post("/ai/summary", json={"resume_id": resume["id"]})
    assert response.status_code == 404


def test_ai_provider_errors_are_mapped(client, monkeypatch):
    _login(client)
    resume = _resume(client)

    async def fake_json(prompt, settings):
        raise ai_client.AIProviderError("AI provider request failed")

    monkeypatch.setattr(ai_client, "generate_json", fake_json)
    response = client.post("/ai/summary", json={"resume_id": resume["id"]})
    assert response.status_code == 502
    assert response.json()["message"] == "AI provider request failed"


def test_parse_job_description(client, monkeypatch):
    _login(client)

    async def fake_json(prompt, settings):
        return {
            "title": "Backend Engineer",
            "company": "Acme",
            "requirements": ["Python", "Postgres"],
            "keywords": ["FastAPI", "SQL"],
        }

    monkeypatch.setattr(ai_client, "generate_json", fake_json)
    response = client.post("/ai/parse-jd", json={"text": "Backend role at Acme"})
    assert response.status_code == 200
    description = response.json()["jobDescription"]
    assert description["title"] == "Backend Engineer"
    assert description["requirements"] == ["Python", "Postgres"]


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
