"""High-level AI operations used by the /ai routes."""

from app import prompts
from app.core.config import Settings
from app.schemas.ai import (
    EducationMatch,
    HardSkillsMatch,
    JobDescription,
    JobTitleMatch,
    ResumeFix,
    ReviewResponse,
)
from app.services.ai import client


def _as_string_list(value: object, limit: int = 10) -> list[str]:
    if not isinstance(value, list):
        return []
    return [str(item).strip() for item in value if str(item).strip()][:limit]


def _as_dict(value: object) -> dict:
    return value if isinstance(value, dict) else {}


def _as_text(value: object) -> str:
    return str(value).strip() if value is not None else ""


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


def _enrich_fixes(raw_fixes: object, targets: list[dict]) -> list[ResumeFix]:
    targets_by_id = {target["id"]: target for target in targets}
    fixes: list[ResumeFix] = []
    if not isinstance(raw_fixes, list):
        return fixes

    for raw in raw_fixes:
        if not isinstance(raw, dict):
            continue
        target = targets_by_id.get(_as_text(raw.get("target")))
        if target is None:
            continue
        fixes.append(
            ResumeFix(
                id=target["id"],
                section=target["section"],
                section_label=target["section_label"],
                item_index=target["item_index"],
                field=target["field"],
                point_index=target["point_index"],
                label=target["label"],
                original=target["text"],
                suggestion=_as_text(raw.get("suggestion")),
                reason=_as_text(raw.get("reason")),
                boost=max(0, int(raw.get("boost") or 0)),
            )
        )
    return fixes


async def review_resume(
    resume: dict, job_description: str, settings: Settings
) -> ReviewResponse:
    jd_raw = await client.generate_json(
        prompts.job_description_prompt(job_description),
        settings,
        config=prompts.JD_CONFIG,
    )
    jd = prompts.parse_jd(jd_raw, job_description)

    targets = _review_targets(resume)
    prompt = prompts.review_prompt(resume, jd, targets)
    raw = (
        await client.generate_json(prompt, settings, config=prompts.REVIEW_CONFIG)
        if prompt
        else {}
    )
    result = prompts.build_review(resume, jd, targets, raw)

    job_title = dict(result.get("job_title") or {})
    if not job_title.get("current"):
        job_title["current"] = _current_title(resume)

    education = dict(result.get("education") or {})
    if _current_education(resume):
        education["current"] = _current_education(resume)

    return ReviewResponse(
        score=int(result.get("score") or 0),
        potential_score=int(result.get("potential_score") or 0),
        ceiling=int(result.get("ceiling") or 0),
        summary=_as_text(result.get("summary")),
        job_title=JobTitleMatch(**job_title),
        education=EducationMatch(**education),
        skills=HardSkillsMatch(**(result.get("skills") or {})),
        fixes=_enrich_fixes(result.get("fixes"), targets),
        gaps=_as_string_list(result.get("gaps"), limit=10),
        breakdown=result.get("breakdown") or {},
    )


async def parse_job_description(text: str, settings: Settings) -> JobDescription:
    raw = await client.generate_json(
        prompts.job_description_prompt(text),
        settings,
        config=prompts.JD_CONFIG,
    )
    jd = prompts.parse_jd(raw, text)

    return JobDescription(
        title=_as_text(jd.get("title")) or None,
        company=_as_text(jd.get("company")) or None,
        requirements=_as_string_list(jd.get("requirements"), limit=30),
        required_skills=[skill["name"] for skill in jd.get("required_skills") or []],
        preferred_skills=[skill["name"] for skill in jd.get("preferred_skills") or []],
        keywords=_as_string_list(jd.get("keywords"), limit=30),
        education=_as_text(jd.get("education")) or "none",
    )
