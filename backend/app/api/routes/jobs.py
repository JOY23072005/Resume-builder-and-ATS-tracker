"""Profile-aware job matches from live public job boards."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db, get_settings
from app.core.config import Settings
from app.models.user import User
from app.services import jobs_service, resume_service

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.get("/matches")
async def job_matches(
    resume_id: uuid.UUID | None = None,
    query: str | None = Query(default=None, max_length=120),
    limit: int = Query(default=12, ge=1, le=30),
    session: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
):
    """Rank live jobs against the user's resume (or their latest resume).

    When ``resume_id`` is omitted the most recently updated resume is used, so
    the frontend can show useful matches without extra round-trips.
    """
    resume_payload = None

    if resume_id is not None:
        detail = await resume_service.get_resume_detail(session, resume_id, user.id)
        if detail is None:
            raise HTTPException(status_code=404, detail="Resume not found")
        resume_payload = detail.model_dump(mode="json")
    else:
        resumes = await resume_service.list_resumes(session, user.id)
        if resumes:
            detail = await resume_service.get_resume_detail(session, resumes[0].id, user.id)
            if detail is not None:
                resume_payload = detail.model_dump(mode="json")

    result = await jobs_service.match_jobs(resume_payload, query, limit, settings)
    return {
        "success": True,
        "resume_id": str(resume_id) if resume_id else (resume_payload or {}).get("id"),
        "source": result.source,
        "profile_keywords": result.profile_keywords,
        "jobs": [job.model_dump(mode="json") for job in result.jobs],
    }
