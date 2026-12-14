"""Resume section-heading detection (ported from resume-ai-service)."""

import re

HEADINGS: dict[str, list[str]] = {
    "summary": ["summary", "professional summary", "profile", "objective"],
    "education": ["education", "academic background", "academic qualifications"],
    "experience": [
        "experience",
        "professional experience",
        "work experience",
        "employment history",
    ],
    "projects": ["projects", "personal projects"],
    "skills": [
        "skills",
        "technical skills",
        "technical expertise",
        "core competencies",
        "technologies",
    ],
    "achievements": ["achievements", "key achievements", "awards"],
    "certifications": ["certifications"],
    "leadership": ["leadership", "positions of responsibility"],
    "languages": ["languages"],
}


def build_pattern(text: str) -> re.Pattern[str]:
    chars: list[str] = []
    for ch in text.upper():
        if ch == " ":
            chars.append(r"\s+")
        else:
            chars.append(re.escape(ch) + r"\s*")
    return re.compile(rf"^{''.join(chars)}", re.IGNORECASE)


HEADING_PATTERNS: dict[str, list[re.Pattern[str]]] = {
    canonical: [build_pattern(alias) for alias in aliases]
    for canonical, aliases in HEADINGS.items()
}


def match_heading(line: str) -> tuple[str | None, str]:
    stripped = line.strip()
    for canonical, patterns in HEADING_PATTERNS.items():
        for pattern in patterns:
            match = pattern.match(stripped)
            if match:
                return canonical, stripped[match.end() :].strip()
    return None, stripped
