"""Fixed sample resume used by the in-app design preview.

The preview renders this through the same Jinja templates as the PDF exporter,
so the template and density picked in the design panel show the real output
instead of an approximation. Content is intentionally generic - it never leaves
the server as data, only as rendered HTML.
"""

SAMPLE_RESUME: dict = {
    "title": "Sample resume",
    "template": "classic",
    "density": "comfortable",
    "accent": "blue",
    "basics": {
        "name": "Ananya Rao",
        "email": "ananya.rao@example.com",
        "phone": "+91 98765 43210",
        "summary": (
            "Product-minded full-stack engineer with five years shipping reliable "
            "web platforms. Comfortable owning a feature from schema design through "
            "deployment, with a bias for small, measurable improvements."
        ),
        "links": [
            {"label": "LinkedIn", "url": "linkedin.com/in/ananyarao"},
            {"label": "GitHub", "url": "github.com/ananyarao"},
            {"label": "Portfolio", "url": "ananyarao.dev"},
        ],
    },
    "experience": [
        {
            "position": "Senior Software Engineer",
            "company": "Northwind Labs",
            "startDate": "2023-04-01",
            "endDate": "",
            "points": [
                "Led the billing migration to event-driven services, cutting failed payments by 38%.",
                "Shipped a self-serve onboarding flow that lifted activation from 41% to 63%.",
                "Mentored four engineers and ran the weekly design review for the platform group.",
            ],
        },
        {
            "position": "Software Engineer",
            "company": "Bluepeak Systems",
            "startDate": "2021-06-01",
            "endDate": "2023-03-01",
            "points": [
                "Rebuilt the reporting pipeline on Postgres, dropping nightly jobs from 92 to 18 minutes.",
                "Introduced contract tests across 14 services, taking release rollbacks to zero.",
            ],
        },
    ],
    "projects": [
        {
            "title": "Resume Builder",
            "techStack": "React, FastAPI, PostgreSQL",
            "startDate": "2024-02-01",
            "endDate": "",
            "points": [
                "Templating engine that renders ATS-safe PDFs with a live preview.",
                "Role-based workspaces with AI-assisted bullet rewriting.",
            ],
        },
        {
            "title": "Open Transit",
            "techStack": "TypeScript, GTFS, Redis",
            "startDate": "2022-09-01",
            "endDate": "2023-01-01",
            "points": [
                "Real-time arrival predictions for 320 bus stops, cached under 40 ms.",
            ],
        },
    ],
    "education": [
        {
            "degree": "B.Tech, Computer Science",
            "college": "National Institute of Technology, Tiruchirappalli",
            "startDate": "2017-07-01",
            "endDate": "2021-05-01",
            "scoreType": "CGPA",
            "score": "9.2 / 10",
        }
    ],
    "skills": [
        "Python",
        "TypeScript",
        "React",
        "FastAPI",
        "PostgreSQL",
        "Redis",
        "Docker",
        "AWS",
        "Playwright",
        "SQL",
    ],
    "achievements": [
        {"title": "Speaker, PyCon India 2024 - PDF pipelines that do not break"},
        {"title": "Northwind reliability award, 2024"},
        {"title": "Top 1% in a national coding challenge, 2020"},
    ],
    "section_order": [
        {"id": "experience", "visible": True},
        {"id": "projects", "visible": True},
        {"id": "education", "visible": True},
        {"id": "skills", "visible": True},
        {"id": "achievements", "visible": True},
    ],
}
