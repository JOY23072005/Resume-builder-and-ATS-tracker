"""Profile-aware job matching.

Jobs are pulled from two public, key-free job boards (Remotive and Arbeitnow),
normalised into :class:`JobListing` objects and ranked against keywords found in
the user's resume. Responses are cached in-process to stay friendly to the
providers, and a small curated set is used when the network is unavailable so
the UI always has something useful to show.
"""

from __future__ import annotations

import asyncio
import html
import logging
import math
import re
import time
from datetime import datetime, timezone
from functools import lru_cache
from typing import Any, Iterable

import httpx

from app.core.config import Settings
from app.schemas.jobs import JobListing, JobMatchResponse

logger = logging.getLogger(__name__)

REMOTIVE_URL = "https://remotive.com/api/remote-jobs"
ARBEITNOW_URL = "https://www.arbeitnow.com/api/job-board-api"
USER_AGENT = "RAI-ResumeBuilder/1.0 (job matching)"
MAX_DESCRIPTION_CHARS = 340

# Small words that add noise to matching without describing a skill.
STOPWORDS = {
    "and", "the", "for", "with", "you", "your", "our", "are", "was", "were", "will",
    "have", "has", "had", "from", "that", "this", "they", "their", "them", "who",
    "what", "when", "where", "which", "while", "into", "over", "under", "about",
    "across", "after", "before", "also", "more", "most", "some", "such", "than",
    "then", "there", "these", "those", "can", "could", "should", "would", "may",
    "might", "must", "not", "all", "any", "each", "other", "using", "used", "use",
    "work", "working", "worked", "role", "job", "team", "teams", "company", "years",
    "year", "month", "months", "week", "weeks", "day", "days", "plus", "etc",
    "strong", "good", "great", "best", "new", "well", "ability", "experience",
    "experienced", "skills", "skill", "knowledge", "understanding", "familiarity",
    "including", "include", "includes", "preferred", "required", "requirements",
    "responsibilities", "opportunity", "candidate", "candidates", "position",
    "remote", "hybrid", "onsite", "full", "time", "part", "contract", "senior",
    "junior", "lead", "staff", "principal", "manager", "engineer", "developer",
    "designer", "analyst", "specialist", "intern", "and/or", "you'll", "we're",
    "http", "https", "www", "com", "email", "phone", "linkedin", "github",
    "built", "build", "building", "created", "creating", "ran", "led", "managed",
    "maintained", "delivered", "helped", "improved", "responsible", "various",
    "across", "within", "through", "using", "based", "well", "new",
}

_SKIP_BASICS_KEYS = {
    "name", "email", "phone", "url", "website", "linkedin", "github", "location",
    "avatar", "image", "profiles",
}

_cache: dict[str, tuple[float, list[JobListing]]] = {}


def clear_cache() -> None:
    """Test helper / manual refresh hook."""
    _cache.clear()


def _client(settings: Settings) -> httpx.AsyncClient:
    return httpx.AsyncClient(
        timeout=max(1.0, settings.jobs_timeout_seconds),
        headers={"user-agent": USER_AGENT, "accept": "application/json"},
    )


def _strip_html(value: str | None) -> str:
    if not value:
        return ""
    text = re.sub(r"<[^>]+>", " ", value)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"\s+([.,;:!?])", r"\1", text)
    return text[:MAX_DESCRIPTION_CHARS]


def _clean_tags(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    tags: list[str] = []
    for item in value:
        if isinstance(item, str):
            tag = item.strip()
        elif isinstance(item, dict):
            tag = str(item.get("name") or item.get("label") or "").strip()
        else:
            tag = ""
        if tag and tag.lower() not in {existing.lower() for existing in tags}:
            tags.append(tag)
    return tags[:12]


def _as_text(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def _parse_remotive(payload: Any) -> list[JobListing]:
    if not isinstance(payload, dict):
        return []
    jobs: list[JobListing] = []
    for item in payload.get("jobs", []) or []:
        if not isinstance(item, dict):
            continue
        title = _as_text(item.get("title"))
        url = _as_text(item.get("url"))
        if not title or not url:
            continue
        jobs.append(
            JobListing(
                id=f"remotive-{item.get('id') or abs(hash(url))}",
                title=title,
                company=_as_text(item.get("company_name")) or "Unknown company",
                location=_as_text(item.get("candidate_required_location")) or "Remote",
                remote=True,
                url=url,
                tags=_clean_tags(item.get("tags")),
                description=_strip_html(item.get("description")),
                salary=_as_text(item.get("salary")),
                posted_at=_as_text(item.get("publication_date")),
                source="Remotive",
                logo=_as_text(item.get("company_logo")),
            )
        )
    return jobs


def _parse_arbeitnow(payload: Any) -> list[JobListing]:
    if not isinstance(payload, dict):
        return []
    jobs: list[JobListing] = []
    for item in payload.get("data", []) or []:
        if not isinstance(item, dict):
            continue
        title = _as_text(item.get("title"))
        url = _as_text(item.get("url"))
        if not title or not url:
            continue
        created = item.get("created_at")
        if isinstance(created, (int, float)):
            try:
                created = datetime.fromtimestamp(created, tz=timezone.utc).isoformat()
            except (OverflowError, OSError, ValueError):
                created = None
        tags = _clean_tags(list(item.get("tags") or []) + list(item.get("job_types") or []))
        jobs.append(
            JobListing(
                id=f"arbeitnow-{item.get('slug') or abs(hash(url))}",
                title=title,
                company=_as_text(item.get("company_name")) or "Unknown company",
                location=_as_text(item.get("location")) or "Remote",
                remote=bool(item.get("remote")),
                url=url,
                tags=tags,
                description=_strip_html(item.get("description")),
                posted_at=_as_text(created),
                source="Arbeitnow",
            )
        )
    return jobs


async def _fetch_provider(
    client: httpx.AsyncClient, url: str, parser, limit: int
) -> list[JobListing]:
    try:
        response = await client.get(url, params={"limit": limit})
        response.raise_for_status()
        return parser(response.json())
    except (httpx.HTTPError, ValueError, TypeError) as exc:
        logger.warning(
            "Job provider unavailable (%s): %s", type(exc).__name__, str(exc)[:120]
        )
        return []


async def fetch_live_jobs(settings: Settings, limit: int = 80) -> list[JobListing]:
    """Fetch and merge jobs from the public providers, with a short cache."""
    now = time.monotonic()
    cached = _cache.get("live")
    if cached is not None and now - cached[0] < settings.jobs_cache_seconds:
        return cached[1]

    async with _client(settings) as client:
        remotive, arbeitnow = await asyncio.gather(
            _fetch_provider(client, REMOTIVE_URL, _parse_remotive, limit),
            _fetch_provider(client, ARBEITNOW_URL, _parse_arbeitnow, limit),
        )

    merged: list[JobListing] = []
    seen_urls: set[str] = set()
    for job in [*remotive, *arbeitnow]:
        if job.url in seen_urls:
            continue
        seen_urls.add(job.url)
        merged.append(job)

    if merged:
        _cache["live"] = (now, merged)
    return merged


def _iter_strings(value: Any, *, skip_keys: set[str] | None = None) -> Iterable[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, (int, float)):
        return
    elif isinstance(value, dict):
        for key, item in value.items():
            if skip_keys and str(key).lower() in skip_keys:
                continue
            yield from _iter_strings(item, skip_keys=skip_keys)
    elif isinstance(value, list):
        for item in value:
            yield from _iter_strings(item, skip_keys=skip_keys)


_TOKEN_RE = re.compile(r"[A-Za-z][A-Za-z0-9+#.]{1,}")

# Two-letter tokens are noise ("on", "an", "re") except for these real skills.
SHORT_KEYWORDS = {"ai", "bi", "c#", "c++", "ci", "etl", "go", "ml", "qa", "r", "ui", "ux"}


def _keep_token(token: str) -> bool:
    return len(token) >= 3 or token in SHORT_KEYWORDS



@lru_cache(maxsize=4096)
def _keyword_pattern(keyword: str) -> re.Pattern[str]:
    """Match a keyword on word boundaries (so 'react' does not hit 'create')."""
    return re.compile(
        rf"(?<![\w+#.]){re.escape(keyword)}(?![\w+#.])", re.IGNORECASE
    )



def _tokens(text: str) -> list[str]:
    return [
        token.lower()
        for token in _TOKEN_RE.findall(text)
        if _keep_token(token.lower()) and token.lower() not in STOPWORDS
    ]


def profile_keywords(resume: dict[str, Any] | None) -> tuple[list[str], dict[str, str]]:
    """Return (keywords, display labels) extracted from a resume payload."""
    if not resume:
        return [], {}

    parts: list[str] = []
    basics = resume.get("basics") or {}
    parts.extend(_iter_strings(basics, skip_keys=_SKIP_BASICS_KEYS))
    for field in ("skills", "experience", "projects", "education", "achievements"):
        parts.extend(_iter_strings(resume.get(field)))

    labels: dict[str, str] = {}
    for part in parts:
        for raw in _TOKEN_RE.findall(part):
            token = raw.lower()
            if token in STOPWORDS or not _keep_token(token):
                continue
            labels.setdefault(token, raw)
            if len(labels) >= 80:
                break
        if len(labels) >= 80:
            break

    # Prefer skills and titles by preserving first-seen order.
    return list(labels.keys()), labels


def _job_haystack(job: JobListing) -> str:
    return " ".join(
        [job.title, job.company, job.location or "", " ".join(job.tags), job.description]
    ).lower()


def _score(job: JobListing, keywords: list[str], query_tokens: list[str]) -> tuple[int, list[str]]:
    haystack = _job_haystack(job)
    title = job.title.lower()
    tags = " ".join(job.tags).lower()

    matched: list[str] = []
    for keyword in keywords:
        if _keyword_pattern(keyword).search(haystack):
            matched.append(keyword)

    # A title hit matters more than a body mention, so bump coverage.
    title_hits = sum(1 for keyword in keywords if _keyword_pattern(keyword).search(title))
    tag_hits = sum(1 for keyword in keywords if _keyword_pattern(keyword).search(tags))

    denominator = max(4, min(len(keywords), 8))
    effective = len(matched) + 0.75 * title_hits + 0.35 * tag_hits
    coverage = 1 - math.exp(-effective / (0.55 * denominator))
    score = round(8 + 91 * coverage)

    if query_tokens:
        query_hits = sum(
            1 for token in query_tokens if _keyword_pattern(token).search(haystack)
        )
        score += min(12, 4 * query_hits)
        matched.extend(
            token
            for token in query_tokens
            if _keyword_pattern(token).search(haystack) and token not in matched
        )

    return max(0, min(99, score)), matched


def rank_jobs(
    jobs: list[JobListing],
    keywords: list[str],
    *,
    query: str | None = None,
    limit: int = 12,
    labels: dict[str, str] | None = None,
) -> list[JobListing]:
    query_tokens = _tokens(query or "")
    ranked: list[tuple[int, JobListing]] = []

    for job in jobs:
        score, matched = _score(job, keywords, query_tokens)
        display = [labels.get(token, token) for token in matched] if labels else matched
        ranked.append(
            (
                score,
                job.model_copy(
                    update={
                        "match_score": score,
                        "matched_skills": display[:6],
                    }
                ),
            )
        )

    ranked.sort(key=lambda item: (item[0], item[1].posted_at or ""), reverse=True)
    return [job for _, job in ranked[:limit]]


SEED_JOBS: list[JobListing] = [
    JobListing(
        id="seed-frontend",
        title="Senior Frontend Engineer",
        company="Northstar Labs",
        location="Remote - Europe",
        remote=True,
        url="https://remotive.com/remote-jobs/software-dev",
        tags=["React", "TypeScript", "Design Systems", "CSS"],
        description=(
            "Build polished product interfaces with React and TypeScript. You will own "
            "design-system components, accessibility and performance across a modern "
            "web app used by thousands of teams."
        ),
        salary="$120k - $150k",
        source="Curated",
    ),
    JobListing(
        id="seed-backend",
        title="Backend Engineer, Platform",
        company="Cobalt Systems",
        location="Remote - Worldwide",
        remote=True,
        url="https://remotive.com/remote-jobs/software-dev",
        tags=["Python", "FastAPI", "PostgreSQL", "Docker"],
        description=(
            "Design reliable APIs and data pipelines with Python, FastAPI and "
            "PostgreSQL. Own services end to end, from schema design to deployment "
            "and observability."
        ),
        salary="$110k - $145k",
        source="Curated",
    ),
    JobListing(
        id="seed-fullstack",
        title="Full-Stack Product Engineer",
        company="Orbit Studio",
        location="Hybrid - Berlin",
        remote=False,
        url="https://remotive.com/remote-jobs/software-dev",
        tags=["React", "Node.js", "TypeScript", "SQL"],
        description=(
            "Ship customer-facing features across a React frontend and a Node API. "
            "Work closely with design and product in short, focused cycles."
        ),
        source="Curated",
    ),
    JobListing(
        id="seed-data",
        title="Data Analyst",
        company="Tessellate",
        location="Remote - US",
        remote=True,
        url="https://remotive.com/remote-jobs/data",
        tags=["SQL", "Python", "Tableau", "Analytics"],
        description=(
            "Turn product and revenue data into decisions. Build SQL models, maintain "
            "dashboards and partner with go-to-market teams on experiments."
        ),
        salary="$95k - $120k",
        source="Curated",
    ),
    JobListing(
        id="seed-ml",
        title="Machine Learning Engineer",
        company="Lumen AI",
        location="Remote - EU",
        remote=True,
        url="https://remotive.com/remote-jobs/software-dev",
        tags=["Python", "PyTorch", "LLMs", "MLOps"],
        description=(
            "Take models from notebook to production. Build evaluation pipelines, "
            "serve LLM-powered features and monitor quality in production."
        ),
        salary="$130k - $170k",
        source="Curated",
    ),
    JobListing(
        id="seed-devops",
        title="DevOps / Platform Engineer",
        company="Harbor Cloud",
        location="Remote - Worldwide",
        remote=True,
        url="https://remotive.com/remote-jobs/devops",
        tags=["AWS", "Kubernetes", "Terraform", "CI/CD"],
        description=(
            "Own the deployment platform: Kubernetes, Terraform and CI/CD. Improve "
            "developer experience and keep production boring."
        ),
        source="Curated",
    ),
    JobListing(
        id="seed-product",
        title="Product Manager, Growth",
        company="Fable",
        location="Remote - US",
        remote=True,
        url="https://remotive.com/remote-jobs/product",
        tags=["Product", "Experimentation", "Analytics", "Roadmap"],
        description=(
            "Own the activation and retention roadmap. Run experiments, talk to users "
            "and work with design and engineering to ship measurable improvements."
        ),
        source="Curated",
    ),
    JobListing(
        id="seed-design",
        title="Product Designer",
        company="Mint & Co",
        location="Remote - Europe",
        remote=True,
        url="https://remotive.com/remote-jobs/design",
        tags=["Figma", "Design Systems", "Prototyping", "UX"],
        description=(
            "Shape end-to-end product experiences, from research and flows to polished "
            "UI. Maintain a thoughtful design system and prototype quickly."
        ),
        source="Curated",
    ),
]


async def match_jobs(
    resume: dict[str, Any] | None,
    query: str | None,
    limit: int,
    settings: Settings,
) -> JobMatchResponse:
    keywords, _labels = profile_keywords(resume)
    if query:
        for token in _tokens(query):
            if token not in keywords:
                keywords.append(token)

    live = await fetch_live_jobs(settings)
    source = "live" if live else "curated"
    jobs = live or list(SEED_JOBS)
    ranked = rank_jobs(jobs, keywords, query=query, limit=limit, labels=_labels)

    return JobMatchResponse(
        jobs=ranked,
        source=source,
        profile_keywords=keywords[:20],
    )
