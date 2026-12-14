"""High-level AI operations used by the /ai routes."""

from app.core.config import Settings
from app.schemas.ai import AtsScoreResponse, JobDescription, SuggestionResponse, SummaryResponse
from app.services.ai import client, prompts
from app.services.ai.client import AIProviderError


def _as_string_list(value: object, limit: int = 10) -> list[str]:
    if not isinstance(value, list):
        return []
    return [str(item).strip() for item in value if str(item).strip()][:limit]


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
