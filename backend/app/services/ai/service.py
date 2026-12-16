"""High-level AI operations used by the /ai routes."""

from app import prompts
from app.core.config import Settings
from app.schemas.ai import (
    AtsScoreResponse,
    EducationMatch,
    HardSkillsMatch,
    JobDescription,
    JobTitleMatch,
    ResumeFix,
    ReviewResponse,
    SuggestionResponse,
    SummaryResponse,
)
from app.services.ai import client
from app.services.ai.client import AIProviderError

MAX_REVIEW_FIXES = 10
MIN_FIX_BOOST = 1
MAX_FIX_BOOST = 15


def _as_string_list(value: object, limit: int = 10) -> list[str]:
    if not isinstance(value, list):
        return []
    return [str(item).strip() for item in value if str(item).strip()][:limit]


def _as_dict(value: object) -> dict:
    return value if isinstance(value, dict) else {}


def _as_text(value: object) -> str:
    return str(value).strip() if value is not None else ""


def _as_bool(value: object) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in {"true", "yes", "1", "matched"}
    return bool(value)


def _as_int(value: object, low: int, high: int, default: int = 0) -> int:
    try:
        number = int(float(value))
    except (TypeError, ValueError):
        number = default
    return max(low, min(high, number))


def _review_targets(resume: dict) -> list[dict]:
    """Flatten the editable paragraphs/bullets of a resume into fix targets."""
    targets: list[dict] = []

    basics = _as_dict(resume.get("basics"))
    summary = basics.get("summary")
    if isinstance(summary, str) and summary.strip():
        targets.append(
            {
                "id": "basics.summary",
                "section": "basics",
                "section_label": "Summary",
                "item_index": None,
                "field": "summary",
                "point_index": None,
                "label": "Professional summary",
                "text": summary,
            }
        )

    for section, section_label in (("experience", "Experience"), ("projects", "Projects")):
        items = resume.get(section)
        if not isinstance(items, list):
            continue
        for item_index, item in enumerate(items):
            item = _as_dict(item)
            points = item.get("points")
            if not isinstance(points, list):
                continue
            heading = _as_text(item.get("position") or item.get("title"))
            heading_suffix = f" · {heading}" if heading else ""
            for point_index, point in enumerate(points):
                if not isinstance(point, str) or not point.strip():
                    continue
                targets.append(
                    {
                        "id": f"{section}[{item_index}].points[{point_index}]",
                        "section": section,
                        "section_label": section_label,
                        "item_index": item_index,
                        "field": "points",
                        "point_index": point_index,
                        "label": (
                            f"{section_label} #{item_index + 1}{heading_suffix}"
                            f" · Bullet {point_index + 1}"
                        ),
                        "text": point,
                    }
                )

    return targets


def _current_title(resume: dict) -> str:
    experience = resume.get("experience")
    if not isinstance(experience, list):
        return ""
    for item in experience:
        position = _as_text(_as_dict(item).get("position"))
        if position:
            return position
    return ""


def _current_education(resume: dict) -> str:
    education = resume.get("education")
    if not isinstance(education, list):
        return ""
    for item in education:
        item = _as_dict(item)
        degree = _as_text(item.get("degree"))
        college = _as_text(item.get("college"))
        if degree and college:
            return f"{degree}, {college}"
        if degree or college:
            return degree or college
    return ""


def _build_fixes(raw_fixes: object, targets: list[dict]) -> list[ResumeFix]:
    if not isinstance(raw_fixes, list):
        return []

    targets_by_id = {target["id"]: target for target in targets}
    fixes_by_target: dict[str, ResumeFix] = {}

    for raw in raw_fixes:
        if not isinstance(raw, dict):
            continue
        target_id = _as_text(raw.get("target"))
        target = targets_by_id.get(target_id)
        if target is None or target_id in fixes_by_target:
            continue
        suggestion = _as_text(raw.get("suggestion"))
        if not suggestion or suggestion == target["text"].strip():
            continue
        fixes_by_target[target_id] = ResumeFix(
            id=target_id,
            section=target["section"],
            section_label=target["section_label"],
            item_index=target["item_index"],
            field=target["field"],
            point_index=target["point_index"],
            label=target["label"],
            original=target["text"],
            suggestion=suggestion,
            reason=_as_text(raw.get("reason")),
            boost=_as_int(
                raw.get("boost"),
                MIN_FIX_BOOST,
                MAX_FIX_BOOST,
                default=5,
            ),
        )

    # Keep the fixes in resume order (summary, then each section bullet by bullet)
    # instead of trusting the order the model returned.
    fixes = [
        fixes_by_target[target["id"]]
        for target in targets
        if target["id"] in fixes_by_target
    ]
    return fixes[:MAX_REVIEW_FIXES]


async def ats_score(resume: dict, job_description: str, settings: Settings) -> AtsScoreResponse:
    payload = await client.generate_json(prompts.ats_prompt(resume, job_description), settings)

    try:
        score = int(float(payload.get("score", 0)))
    except (TypeError, ValueError):
        score = 0
    score = max(0, min(100, score))

    return AtsScoreResponse(
        score=score,
        matched_keywords=_as_string_list(payload.get("matched_keywords")),
        missing_keywords=_as_string_list(payload.get("missing_keywords")),
        suggestions=_as_string_list(payload.get("suggestions"), limit=5),
    )


async def review_resume(
    resume: dict, job_description: str, settings: Settings
) -> ReviewResponse:
    targets = _review_targets(resume)
    payload = await client.generate_json(
        prompts.review_prompt(resume, job_description, targets), settings
    )

    job_title = _as_dict(payload.get("job_title"))
    education = _as_dict(payload.get("education"))
    skills = _as_dict(payload.get("skills"))

    return ReviewResponse(
        score=_as_int(payload.get("score"), 0, 100),
        summary=_as_text(payload.get("summary")),
        job_title=JobTitleMatch(
            matched=_as_bool(job_title.get("matched")),
            current=_as_text(job_title.get("current")) or _current_title(resume),
            expected=_as_text(job_title.get("expected")),
            note=_as_text(job_title.get("note")),
        ),
        education=EducationMatch(
            matched=_as_bool(education.get("matched")),
            current=_as_text(education.get("current")) or _current_education(resume),
            expected=_as_text(education.get("expected")),
            note=_as_text(education.get("note")),
        ),
        skills=HardSkillsMatch(
            matched=_as_bool(skills.get("matched")),
            matched_keywords=_as_string_list(skills.get("matched_keywords")),
            missing_keywords=_as_string_list(skills.get("missing_keywords")),
        ),
        fixes=_build_fixes(payload.get("fixes"), targets),
    )


async def suggest_section(
    resume: dict, section: str, job_description: str | None, settings: Settings
) -> SuggestionResponse:
    payload = await client.generate_json(
        prompts.suggestion_prompt(resume, section, job_description), settings
    )
    suggestions = _as_string_list(payload.get("suggestions"), limit=5)
    if not suggestions:
        raise AIProviderError("AI returned no suggestions")
    return SuggestionResponse(section=section, suggestions=suggestions)


async def generate_summary(
    resume: dict, job_description: str | None, settings: Settings
) -> SummaryResponse:
    payload = await client.generate_json(
        prompts.summary_prompt(resume, job_description), settings
    )
    summary = str(payload.get("summary", "")).strip()
    if not summary:
        raise AIProviderError("AI returned no summary")
    return SummaryResponse(summary=summary)


async def parse_job_description(text: str, settings: Settings) -> JobDescription:
    payload = await client.generate_json(prompts.job_description_prompt(text), settings)

    title = payload.get("title")
    company = payload.get("company")
    return JobDescription(
        title=str(title).strip() if title else None,
        company=str(company).strip() if company else None,
        requirements=_as_string_list(payload.get("requirements"), limit=30),
        keywords=_as_string_list(payload.get("keywords"), limit=30),
    )
