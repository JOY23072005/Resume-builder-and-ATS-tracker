"""Resume CRUD and public-sharing endpoints."""

import asyncio
import logging
import uuid

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.concurrency import run_in_threadpool
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db, get_settings
from app.core.config import Settings
from app.models.user import User
from app.schemas.resume import (
    ResumeCreateRequest,
    ResumePreviewRequest,
    ResumeRecord,
    ResumeSummary,
    ResumeUpdateRequest,
    ResumeVisibilityRequest,
)
from app.services import resume_service
from app.services.pdf import render_resume_pdf
from app.services.pdf.specimen import SAMPLE_RESUME
from app.services.pdf.templates import pdf_filename, render_resume_html

logger = logging.getLogger(__name__)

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


@router.post("/{resume_id}/export")
async def export_resume(
    resume_id: uuid.UUID,
    request: Request,
    session: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
):
    resume = await resume_service.get_resume_detail(session, resume_id, user.id)
    if resume is None:
        raise HTTPException(status_code=404, detail="Resume not found")

    resume_payload = resume.model_dump(mode="json")
    semaphore: asyncio.Semaphore = request.app.state.pdf_semaphore
    timeout_seconds = max(settings.pdf_timeout_ms, 1) / 1000

    try:
        async with semaphore:
            pdf_bytes = await asyncio.wait_for(
                run_in_threadpool(
                    render_resume_pdf,
                    resume_payload,
                    settings,
                    str(request.base_url),
                ),
                timeout=timeout_seconds,
            )
    except asyncio.TimeoutError:
        raise HTTPException(status_code=504, detail="PDF rendering timed out") from None
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("PDF export failed: %s", exc)
        raise HTTPException(status_code=500, detail="Failed to generate PDF") from exc

    filename = pdf_filename(resume.title)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Cache-Control": "private, no-store",
        },
    )


@router.post("/preview")
async def preview_resume(
    payload: ResumePreviewRequest | None = None,
    user: User = Depends(get_current_user),
):
    """Render the exporter's own HTML for the in-app preview.

    With a ``resume`` payload this is the live editor preview of the draft being
    edited; without one it is the fixed sample the design dialog compares
    designs on. Either way the markup comes from the PDF renderer, so the
    preview cannot drift from the exported file.
    """
    if payload is not None and payload.resume:
        data = dict(payload.resume)
    else:
        data = dict(SAMPLE_RESUME)

    if payload is not None and payload.template:
        data["template"] = payload.template
    if payload is not None and payload.density:
        data["density"] = payload.density
    if payload is not None and payload.accent:
        data["accent"] = payload.accent

    return Response(
        content=render_resume_html(data),
        media_type="text/html",
        headers={"Cache-Control": "private, no-store"},
    )

