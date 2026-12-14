"""Resume CRUD and public-sharing endpoints."""

import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.resume import (
    ResumeCreateRequest,
    ResumeDetail,
    ResumeRecord,
    ResumeSummary,
    ResumeUpdateRequest,
    ResumeVisibilityRequest,
)
from app.services import resume_service

router = APIRouter(prefix="/resume", tags=["resume"])


@router.post("", status_code=201)
async def create_resume(
    payload: ResumeCreateRequest | None = None,
    session: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    title = payload.title if payload else None
    resume = await resume_service.create_resume(session, user.id, title)
    return {
        "success": True,
        "resume": ResumeRecord.model_validate(resume).model_dump(mode="json"),
    }


@router.get("")
async def list_resumes(
    session: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    resumes = await resume_service.list_resumes(session, user.id)
    return {
        "success": True,
        "resumes": [
            ResumeSummary.model_validate(resume).model_dump(mode="json") for resume in resumes
        ],
    }


@router.get("/r/{slug}")
async def get_public_resume(slug: str, session: AsyncSession = Depends(get_db)):
    resume = await resume_service.get_public_resume(session, slug)
    if resume is None:
        raise HTTPException(status_code=404, detail="Resume not found")
    return {"success": True, "resume": resume}


@router.get("/{resume_id}")
async def get_resume(
    resume_id: uuid.UUID,
    session: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    resume = await resume_service.get_resume_detail(session, resume_id, user.id)
    if resume is None:
        raise HTTPException(status_code=404, detail="Resume not found")
    return {"success": True, "resume": resume.model_dump(mode="json")}


@router.put("/{resume_id}")
async def update_resume(
    resume_id: uuid.UUID,
    payload: ResumeUpdateRequest,
    session: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    await resume_service.update_resume(session, resume_id, user.id, payload)
    return {"success": True, "message": "Resume updated successfully"}


@router.delete("/{resume_id}")
async def delete_resume(
    resume_id: uuid.UUID,
    session: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    await resume_service.delete_resume(session, resume_id, user.id)
    return {"success": True, "message": "Resume deleted successfully"}


@router.patch("/{resume_id}/public")
async def toggle_public_resume(
    resume_id: uuid.UUID,
    payload: ResumeVisibilityRequest,
    session: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    await resume_service.set_resume_visibility(session, resume_id, user.id, payload.is_public)
    return {"success": True}
