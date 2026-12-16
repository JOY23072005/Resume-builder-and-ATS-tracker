import pytest

from app.services import auth_service
from app.services.pdf.specimen import SAMPLE_RESUME
from app.services.pdf.templates import render_resume_html

LIVE_RESUME = {
    "title": "Live Draft",
    "template": "classic",
    "density": "comfortable",
    "basics": {
        "name": "Jane Doe",
        "email": "jane@example.com",
        "phone": "+1 555 0100",
        "summary": "Backend engineer focused on reliable APIs.",
    },
    "education": [],
    "experience": [
        {
            "position": "Software Engineer",
            "company": "Acme Corp",
            "startDate": "2022-06-01",
            "endDate": "",
            "points": ["Built FastAPI services"],
        }
    ],
    "projects": [],
    "skills": ["Python", "FastAPI"],
    "achievements": [],
    "section_order": [
        {"id": "experience", "visible": True},
        {"id": "projects", "visible": True},
        {"id": "education", "visible": True},
        {"id": "skills", "visible": True},
        {"id": "achievements", "visible": True},
    ],
}


@pytest.fixture(autouse=True)
def fixed_otp(monkeypatch):
    monkeypatch.setattr(auth_service, "generate_otp", lambda: "123456")


def _login(client, email="preview@example.com"):
    client.post(
        "/auth/signup",
        json={"name": "Preview User", "email": email, "password": "secret123"},
    )
    client.post("/auth/send-verification-otp", json={"email": email})
    client.post("/auth/verify-email", json={"email": email, "otp": "123456"})
    client.post("/auth/login", json={"email": email, "password": "secret123"})


def test_preview_defaults_to_the_sample_resume(client):
    _login(client)

    response = client.post("/resume/preview", json={})

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert response.headers["cache-control"] == "private, no-store"
    assert SAMPLE_RESUME["basics"]["name"] in response.text
    assert SAMPLE_RESUME["experience"][0]["company"] in response.text
    assert "<!DOCTYPE html>" in response.text


def test_preview_requires_auth(client):
    assert client.post("/resume/preview", json={}).status_code == 401


def test_preview_renders_a_supplied_resume_instead_of_the_sample(client):
    """The editor preview must follow edits, so a draft overrides the sample."""
    _login(client)

    response = client.post("/resume/preview", json={"resume": LIVE_RESUME})

    assert response.status_code == 200
    assert "Jane Doe" in response.text
    assert "Acme Corp" in response.text
    assert SAMPLE_RESUME["basics"]["name"] not in response.text


def test_preview_honours_section_visibility_of_the_supplied_resume(client):
    _login(client)
    hidden = {
        **LIVE_RESUME,
        "section_order": [
            {"id": "experience", "visible": False},
            {"id": "skills", "visible": True},
        ],
    }

    response = client.post("/resume/preview", json={"resume": hidden})

    assert "Acme Corp" not in response.text
    assert "FastAPI" in response.text


def test_preview_escapes_user_data(client):
    _login(client)
    hostile = {
        **LIVE_RESUME,
        "basics": {**LIVE_RESUME["basics"], "name": "<script>alert(1)</script>"},
    }

    response = client.post("/resume/preview", json={"resume": hostile})

    assert "<script>alert(1)</script>" not in response.text
    assert "&lt;script&gt;" in response.text


@pytest.mark.parametrize(
    ("template", "expected", "unexpected"),
    [
        ("classic", "skills-line", 'class="layout"'),
        ("modern", 'class="layout"', "skills-line"),
        ("minimal", "border-bottom: 2px solid", 'class="layout"'),
    ],
)
def test_preview_honours_template(client, template, expected, unexpected):
    _login(client)

    response = client.post("/resume/preview", json={"template": template})

    assert response.status_code == 200
    assert expected in response.text
    assert unexpected not in response.text


def test_preview_defaults_to_the_blue_accent(client):
    _login(client)

    response = client.post("/resume/preview", json={"template": "classic"})

    assert "border-bottom: 1px solid #2563eb" in response.text


@pytest.mark.parametrize(
    ("accent", "hex_color"),
    [
        ("ink", "#1f2937"),
        ("navy", "#1e3a5f"),
        ("blue", "#2563eb"),
        ("teal", "#0f766e"),
        ("green", "#15803d"),
        ("plum", "#5b21b6"),
    ],
)
def test_preview_honours_accent(client, accent, hex_color):
    _login(client)

    response = client.post(
        "/resume/preview", json={"template": "minimal", "accent": accent}
    )

    assert response.status_code == 200
    assert f"border-bottom: 2px solid {hex_color}" in response.text


def test_preview_accent_replaces_the_links_too(client):
    _login(client)

    response = client.post(
        "/resume/preview", json={"template": "classic", "accent": "teal"}
    )

    assert "color: #0f766e" in response.text


def test_preview_accent_literal_matches_the_palette():
    from typing import Literal, get_args, get_origin

    from app.schemas.resume import ResumePreviewRequest
    from app.services.pdf.accents import ACCENTS

    annotation = ResumePreviewRequest.model_fields["accent"].annotation
    literal = next(
        arg for arg in get_args(annotation) if get_origin(arg) is Literal
    )
    assert set(get_args(literal)) == set(ACCENTS)


def test_preview_applies_accent_to_a_supplied_resume(client):
    _login(client)

    response = client.post(
        "/resume/preview",
        json={"resume": LIVE_RESUME, "accent": "green"},
    )

    assert "color: #15803d" in response.text


def test_preview_rejects_unknown_accent(client):
    _login(client)

    response = client.post("/resume/preview", json={"accent": "neon"})

    assert response.status_code == 422


@pytest.mark.parametrize(
    ("density", "margin"),
    [("compact", "8mm"), ("comfortable", "10mm"), ("spacious", "15mm")],
)
def test_preview_honours_density(client, density, margin):
    _login(client)

    response = client.post("/resume/preview", json={"density": density})

    assert response.status_code == 200
    assert f"margin: {margin}" in response.text


def test_preview_design_overrides_a_supplied_resume(client):
    _login(client)

    response = client.post(
        "/resume/preview",
        json={"resume": LIVE_RESUME, "template": "modern", "density": "spacious"},
    )

    assert 'class="layout"' in response.text
    assert "margin: 15mm" in response.text


@pytest.mark.parametrize(
    ("template", "density"),
    [("classic", "compact"), ("classic", "spacious"), ("modern", "comfortable")],
)
def test_preview_renders_the_same_markup_as_the_pdf(client, template, density):
    """Both paths share one renderer, so a preview cannot drift from the export."""
    _login(client)
    expected = render_resume_html(
        {**SAMPLE_RESUME, "template": template, "density": density}
    )

    response = client.post(
        "/resume/preview", json={"template": template, "density": density}
    )

    assert response.text == expected


def test_preview_renders_a_draft_exactly_like_the_pdf(client):
    _login(client)

    response = client.post("/resume/preview", json={"resume": LIVE_RESUME})

    assert response.text == render_resume_html(LIVE_RESUME)


def test_preview_rejects_unknown_template(client):
    _login(client)

    response = client.post("/resume/preview", json={"template": "fancy"})

    assert response.status_code == 422


def test_preview_rejects_unknown_density(client):
    _login(client)

    response = client.post("/resume/preview", json={"density": "roomy"})

    assert response.status_code == 422
