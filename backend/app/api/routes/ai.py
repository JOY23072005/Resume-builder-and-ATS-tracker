"""Synchronous AI endpoints (Gemini) and resume parsing."""

import uuid

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import ai_rate_limit, get_current_user, get_db, get_settings
from app.core.config import Settings
from app.models.user import User
from app.schemas.ai import (
    AtsScoreRequest,
    JobDescriptionRequest,
    ParseResumeResponse,
    ReviewRequest,
    SuggestRequest,
    SummaryRequest,
)
from app.services import resume_service
from app.services.ai import service as ai_service
from app.services.ai.client import (
    AIConfigurationError,
    AIProviderError,
    AITimeoutError,
)
from app.services.parsers import SUPPORTED_EXTENSIONS, ParserFactory

router = APIRouter(prefix="/ai", tags=["ai"])

MAX_UPLOAD_BYTES = 10 * 1024 * 1024


async def _resume_or_404(session: AsyncSession, resume_id: uuid.UUID, user: User) -> dict:
    resume = await resume_service.get_resume_detail(session, resume_id, user.id)
    if resume is None:
        raise HTTPException(status_code=404, detail="Resume not found")
    return resume.model_dump(mode="json")


def _map_ai_error(exc: Exception) -> HTTPException:
    if isinstance(exc, AIConfigurationError):
        return HTTPException(status_code=503, detail="AI service is not configured")
    if isinstance(exc, AITimeoutError):
        return HTTPException(status_code=504, detail="AI request timed out")
    if isinstance(exc, AIProviderError):
        return HTTPException(status_code=502, detail=str(exc))
    return HTTPException(status_code=500, detail="AI request failed")


@router.post("/ats-score", dependencies=[Depends(ai_rate_limit)])
async def ats_score(
    payload: AtsScoreRequest,
    session: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
):
    resume = await _resume_or_404(session, payload.resume_id, user)
    try:
        result = await ai_service.ats_score(resume, payload.text, settings)
    except Exception as exc:
        raise _map_ai_error(exc) from exc

    return {"success": True, **result.model_dump()}


@router.post("/review", dependencies=[Depends(ai_rate_limit)])
async def review(
    payload: ReviewRequest,
    session: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
):
    stored = await _resume_or_404(session, payload.resume_id, user)
    resume = payload.resume if payload.resume else stored
    try:
        result = await ai_service.review_resume(resume, payload.text, settings)
    except Exception as exc:
        raise _map_ai_error(exc) from exc

    return {"success": True, **result.model_dump()}


@router.post("/suggest", dependencies=[Depends(ai_rate_limit)])
async def suggest(
    payload: SuggestRequest,
    session: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
):
    resume = await _resume_or_404(session, payload.resume_id, user)
    try:
        result = await ai_service.suggest_section(
            resume, payload.section, payload.job_description, settings
        )
    except Exception as exc:
        raise _map_ai_error(exc) from exc

    return {"success": True, **result.model_dump()}


@router.post("/summary", dependencies=[Depends(ai_rate_limit)])
async def summary(
    payload: SummaryRequest,
    session: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
):
    resume = await _resume_or_404(session, payload.resume_id, user)
    try:
        result = await ai_service.generate_summary(resume, payload.job_description, settings)
    except Exception as exc:
        raise _map_ai_error(exc) from exc

    return {"success": True, **result.model_dump()}


@router.post("/parse-jd", dependencies=[Depends(ai_rate_limit)])
async def parse_job_description(
    payload: JobDescriptionRequest,
    settings: Settings = Depends(get_settings),
    _: User = Depends(get_current_user),
):
    try:
        result = await ai_service.parse_job_description(payload.text, settings)
    except Exception as exc:
        raise _map_ai_error(exc) from exc

    return {"success": True, "jobDescription": result.model_dump()}


@router.post(
    "/parse-resume",
    response_model=ParseResumeResponse,
    dependencies=[Depends(ai_rate_limit)],
)
async def parse_resume(
    file: UploadFile = File(...),
    _: User = Depends(get_current_user),
):
    filename = file.filename or ""
    extension = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if extension not in SUPPORTED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Unsupported file type.")

    content = await file.read()
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=400, detail="File is too large (max 10 MB).")

    try:
        parser = ParserFactory.get_parser(filename)
        document = parser.parse(content)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Failed to parse the resume file") from exc

    return ParseResumeResponse(
        format=extension.lstrip("."),
        parsedDocument=document,
    )
