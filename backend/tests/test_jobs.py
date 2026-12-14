import pytest

from app.schemas.jobs import JobListing
from app.services import auth_service, jobs_service

REMOTIVE_PAYLOAD = {
    "jobs": [
        {
            "id": 101,
            "url": "https://remotive.com/jobs/101",
            "title": "Backend Engineer",
            "company_name": "Acme",
            "company_logo": "https://example.com/acme.png",
            "candidate_required_location": "Remote - EU",
            "salary": "$100k",
            "publication_date": "2026-01-02T00:00:00",
            "tags": ["Python", "FastAPI"],
            "description": "<p>Build <strong>PostgreSQL</strong> APIs.</p>",
        }
    ]
}

ARBEITNOW_PAYLOAD = {
    "data": [
        {
            "slug": "frontend-berlin",
            "url": "https://arbeitnow.com/jobs/frontend-berlin",
            "title": "Frontend Developer",
            "company_name": "Orbit",
            "location": "Berlin",
            "remote": False,
            "created_at": 1767225600,
            "tags": ["React", "TypeScript"],
            "job_types": ["full_time"],
            "description": "<div>Design systems and <em>accessibility</em>.</div>",
        }
    ]
}


@pytest.fixture(autouse=True)
def reset_jobs_cache():
    jobs_service.clear_cache()
    yield
    jobs_service.clear_cache()


@pytest.fixture(autouse=True)
def fixed_otp(monkeypatch):
    monkeypatch.setattr(auth_service, "generate_otp", lambda: "123456")


def _login(client, email="jobs@example.com"):
    client.post(
        "/auth/signup",
        json={"name": "Jobs User", "email": email, "password": "secret123"},
    )
    client.post("/auth/send-verification-otp", json={"email": email})
    client.post("/auth/verify-email", json={"email": email, "otp": "123456"})
    client.post("/auth/login", json={"email": email, "password": "secret123"})


def _resume(client):
    resume = client.post("/resume", json={"title": "Jobs Resume"}).json()["resume"]
    payload = {
        "title": "Jobs Resume",
        "basics": {"name": "Jobs User", "headline": "Backend Engineer"},
        "skills": ["Python", "FastAPI", "PostgreSQL"],
        "experience": [
            {"position": "Backend Engineer", "company": "Acme", "points": ["Built APIs"]}
        ],
        "section_order": [{"id": "experience", "visible": True}],
    }
    assert client.put(f"/resume/{resume['id']}", json=payload).status_code == 200
    return resume


def _job(**overrides) -> JobListing:
    values = {
        "id": "job-1",
        "title": "Backend Engineer",
        "company": "Acme",
        "url": "https://example.com/1",
        "tags": ["Python", "FastAPI"],
        "description": "Build PostgreSQL APIs.",
    }
    values.update(overrides)
    return JobListing(**values)


def test_parse_remotive_normalizes_jobs():
    jobs = jobs_service._parse_remotive(REMOTIVE_PAYLOAD)

    assert len(jobs) == 1
    job = jobs[0]
    assert job.id.startswith("remotive-")
    assert job.title == "Backend Engineer"
    assert job.company == "Acme"
    assert job.remote is True
    assert job.location == "Remote - EU"
    assert job.tags == ["Python", "FastAPI"]
    assert job.description == "Build PostgreSQL APIs."
    assert job.source == "Remotive"


def test_parse_arbeitnow_normalizes_jobs():
    jobs = jobs_service._parse_arbeitnow(ARBEITNOW_PAYLOAD)

    assert len(jobs) == 1
    job = jobs[0]
    assert job.title == "Frontend Developer"
    assert job.remote is False
    assert job.tags == ["React", "TypeScript", "full_time"]
    assert job.description == "Design systems and accessibility."
    assert job.posted_at and job.posted_at.startswith("2026-01-")


def test_profile_keywords_use_resume_facts_without_contact_details():
    keywords, labels = jobs_service.profile_keywords(
        {
            "basics": {
                "name": "Jane Doe",
                "email": "jane@example.com",
                "headline": "Senior Backend Engineer",
            },
            "skills": ["Python", "FastAPI"],
            "experience": [{"position": "Engineer", "points": ["Built APIs with Docker"]}],
        }
    )

    assert "python" in keywords
    assert "fastapi" in keywords
    assert "docker" in keywords
    assert "jane" not in keywords
    assert "example" not in keywords
    assert labels["fastapi"] == "FastAPI"


def test_keyword_matching_respects_word_boundaries():
    job = _job(
        id="writer",
        title="Content Writer",
        url="https://example.com/writer",
        tags=["Copywriting"],
        description="Create clear articles and social posts for the marketing team.",
    )

    ranked = jobs_service.rank_jobs([job], ["react", "sql"], limit=1)

    # "create" must not count as React, and "posts" must not count as SQL.
    assert ranked[0].match_score == 8
    assert ranked[0].matched_skills == []


def test_rank_jobs_orders_by_profile_overlap():
    designer = _job(
        id="designer",
        title="Product Designer",
        url="https://example.com/designer",
        tags=["Figma", "UX"],
        description="Prototype and design systems.",
    )
    backend = _job(
        id="backend",
        title="Backend Engineer",
        url="https://example.com/backend",
        tags=["Python", "FastAPI"],
        description="Build PostgreSQL APIs with Python.",
    )

    ranked = jobs_service.rank_jobs(
        [designer, backend],
        ["python", "fastapi", "postgresql"],
        labels={"python": "Python", "fastapi": "FastAPI", "postgresql": "PostgreSQL"},
    )

    assert [job.id for job in ranked] == ["backend", "designer"]
    assert ranked[0].match_score > ranked[1].match_score
    assert "Python" in ranked[0].matched_skills


async def test_match_jobs_falls_back_to_curated(monkeypatch, settings):
    async def no_live_jobs(_settings, limit=80):
        return []

    monkeypatch.setattr(jobs_service, "fetch_live_jobs", no_live_jobs)
    result = await jobs_service.match_jobs(
        {"skills": ["Python", "FastAPI"]}, None, 5, settings
    )

    assert result.source == "curated"
    assert result.jobs
    assert len(result.jobs) <= 5
    assert result.jobs[0].match_score > 0


def test_job_matches_endpoint_requires_auth(client):
    assert client.get("/jobs/matches").status_code == 401


def test_job_matches_endpoint_ranks_against_the_resume(client, monkeypatch):
    _login(client)
    resume = _resume(client)

    async def fake_live_jobs(_settings, limit=80):
        return [
            _job(
                id="designer",
                title="Product Designer",
                url="https://example.com/designer",
                tags=["Figma", "UX"],
                description="Prototype and design systems.",
            ),
            _job(
                id="backend",
                title="Backend Engineer",
                url="https://example.com/backend",
                tags=["Python", "FastAPI"],
                description="Build PostgreSQL APIs with Python.",
            ),
        ]

    monkeypatch.setattr(jobs_service, "fetch_live_jobs", fake_live_jobs)
    response = client.get(f"/jobs/matches?resume_id={resume['id']}&limit=2")

    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["source"] == "live"
    assert [job["id"] for job in body["jobs"]] == ["backend", "designer"]
    assert body["jobs"][0]["match_score"] > body["jobs"][1]["match_score"]
    assert "Python" in body["jobs"][0]["matched_skills"]


def test_job_matches_endpoint_uses_latest_resume(client, monkeypatch):
    _login(client)
    _resume(client)

    async def fake_live_jobs(_settings, limit=80):
        return [_job()]

    monkeypatch.setattr(jobs_service, "fetch_live_jobs", fake_live_jobs)
    response = client.get("/jobs/matches")

    assert response.status_code == 200
    assert response.json()["resume_id"]


def test_job_matches_rejects_a_foreign_resume(client, monkeypatch):
    _login(client, email="owner@example.com")
    resume = _resume(client)
    client.post("/auth/logout")

    _login(client, email="intruder@example.com")

    async def fake_live_jobs(_settings, limit=80):
        return [_job()]

    monkeypatch.setattr(jobs_service, "fetch_live_jobs", fake_live_jobs)
    response = client.get(f"/jobs/matches?resume_id={resume['id']}")

    assert response.status_code == 404


def test_job_matches_validates_limit(client):
    _login(client)
    assert client.get("/jobs/matches?limit=0").status_code == 422
