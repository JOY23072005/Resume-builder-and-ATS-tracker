from app import prompts


RESUME = {
    "basics": {
        "name": "Jane Doe",
        "email": "jane@example.com",
        "phone": "+1 555 123 4567",
        "summary": "Passionate developer who built APIs.",
    },
    "experience": [
        {
            "position": "Engineer",
            "company": "Acme",
            "points": [
                "Responsible for building APIs",
                "Built APIs for billing reports",
                "Built APIs for customer exports",
            ],
        }
    ],
    "projects": [],
    "skills": ["Python", "FastAPI"],
    "education": [{"college": "State University", "degree": "B.Tech in Computer Science"}],
    "achievements": [],
}

JD_TEXT = (
    "Senior Engineer role at Acme. Must know Python, FastAPI and Kubernetes. "
    "Bachelor's degree required. Docker is a plus."
)
RAW_JD = {
    "title": "Senior Engineer",
    "company": "Acme",
    "requirements": ["Python", "FastAPI", "Kubernetes"],
    "required_skills": ["Python", "FastAPI", "Kubernetes", "Rust"],
    "preferred_skills": ["Docker", "Python"],
    "education": "bachelor",
}


def _targets():
    targets = [
        {
            "id": "basics.summary",
            "label": "Professional summary",
            "text": RESUME["basics"]["summary"],
        }
    ]
    for index, point in enumerate(RESUME["experience"][0]["points"]):
        targets.append(
            {
                "id": f"experience[0].points[{index}]",
                "label": "Experience #1 · Engineer · Bullet %d" % (index + 1),
                "text": point,
            }
        )
    return targets


def test_parse_jd_drops_skills_not_in_description_and_dedupes():
    jd = prompts.parse_jd(RAW_JD, JD_TEXT)

    assert [skill["name"] for skill in jd["required_skills"]] == [
        "Python",
        "FastAPI",
        "Kubernetes",
    ]
    assert [skill["name"] for skill in jd["preferred_skills"]] == ["Docker"]
    assert jd["keywords"] == ["Python", "FastAPI", "Kubernetes", "Docker"]
    # None of these appear in the JD text, so they were dropped.
    assert "Rust" not in jd["keywords"]


def test_parse_jd_attaches_same_skill_spellings_and_members():
    text = "Need JS and SQL and Node.js and AWS."
    jd = prompts.parse_jd(
        {
            "required_skills": ["JavaScript", "SQL", "NodeJS", "Amazon Web Services"],
            "preferred_skills": [],
        },
        text,
    )

    javascript, sql, node, aws = jd["required_skills"]
    assert javascript["name"] == "JavaScript"
    assert "JS" in javascript["accept"]
    assert "MySQL" in sql["accept"]
    assert "Node.js" in node["accept"]
    assert "AWS" in aws["accept"]


def test_is_truthful_accepts_plain_rewrites_only():
    jd = prompts.parse_jd(RAW_JD, JD_TEXT)

    ok = prompts.is_truthful(
        "Responsible for building APIs", "Built APIs", jd
    )
    assert ok is True

    # Adds a new number and tool.
    assert prompts.is_truthful(
        "Responsible for building APIs",
        "Built 12 APIs with Kubernetes",
        jd,
    ) is False
    # Inflates responsibility.
    assert prompts.is_truthful(
        "Helped build APIs", "Led building APIs", jd
    ) is False
    # Drops a tool name.
    assert prompts.is_truthful(
        "Built APIs with FastAPI", "Built APIs", jd
    ) is False


def test_review_prompt_is_none_when_nothing_to_fix_and_has_tasks_otherwise():
    jd = prompts.parse_jd(RAW_JD, JD_TEXT)
    targets = _targets()

    prompt = prompts.review_prompt(RESUME, jd, targets)
    assert prompt is not None
    assert "experience[0].points[0]" in prompt
    assert "Do not start" in prompt
    assert "Passionate" in prompt

    clean_targets = [
        {"id": "summary", "label": "Professional summary", "text": "Engineer."}
    ]
    assert prompts.review_prompt(RESUME, jd, clean_targets) is None


def test_build_review_measures_real_boost_and_rejects_bad_rewrites():
    jd = prompts.parse_jd(RAW_JD, JD_TEXT)
    targets = _targets()

    first = prompts.build_review(RESUME, jd, targets, {})
    second = prompts.build_review(RESUME, jd, targets, {})
    assert first["score"] == second["score"]
    assert first["ceiling"] == second["ceiling"]

    raw = {
        "fixes": [
            {"id": "experience[0].points[0]", "suggestion": "Built APIs"},
            {
                "id": "experience[0].points[1]",
                "suggestion": "Built 15 APIs with Kubernetes",
            },
            {"id": "basics.summary", "suggestion": "Developer who built APIs."},
        ]
    }
    result = prompts.build_review(RESUME, jd, targets, raw)

    # The invented-numbers rewrite is rejected; the other two apply.
    assert sorted(fix["target"] for fix in result["fixes"]) == sorted(
        ["basics.summary", "experience[0].points[0]"]
    )
    assert all(fix["boost"] >= 0 for fix in result["fixes"])
    assert result["potential_score"] == result["score"] + sum(
        fix["boost"] for fix in result["fixes"]
    )
