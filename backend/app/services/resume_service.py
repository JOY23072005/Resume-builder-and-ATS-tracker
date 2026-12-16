"""Resume CRUD and ownership-aware queries."""

import time
import uuid
from typing import Any

from fastapi import HTTPException
from slugify import slugify
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.time import utcnow
from app.models.resume import Resume, ResumeData, default_section_order
from app.schemas.resume import ResumeDetail, ResumeUpdateRequest
from app.services.pdf.accents import normalize_accent

DATA_FIELDS = (
    "basics",
    "education",
    "experience",
    "projects",
    "skills",
    "achievements",
    "section_order",
)


def _empty_data() -> dict[str, Any]:
    # Mirrors the database defaults, including the 5 visible sections the React
    # sidebar expects for a brand-new resume.
    return {
        "basics": {},
        "education": [],
        "experience": [],
        "projects": [],
        "skills": [],
        "achievements": [],
        "section_order": default_section_order(),
    }


def _data_from(data: ResumeData | None) -> dict[str, Any]:
    values = _empty_data()
    if data is not None:
        for field in DATA_FIELDS:
            value = getattr(data, field)
            if value is not None:
                values[field] = value
    return values


def _make_slug(title: str) -> str:
    base = slugify(title, lowercase=True, separator="-") or "resume"
    return f"{base}-{int(time.time() * 1000)}"


def _detail_from(resume: Resume, data: ResumeData | None) -> ResumeDetail:
    return ResumeDetail(
        id=resume.id,
        title=resume.title,
        template=resume.template or "classic",
        density=resume.density or "comfortable",
        accent=normalize_accent(resume.accent),
        **_data_from(data),
    )


async def _owned_resume(
    session: AsyncSession, resume_id: uuid.UUID, user_id: uuid.UUID
) -> Resume:
    result = await session.execute(
        select(Resume).where(Resume.id == resume_id, Resume.user_id == user_id)
    )
    resume = result.scalar_one_or_none()
    if resume is None:
        raise HTTPException(status_code=404, detail="Resume not found")
    return resume


async def create_resume(session: AsyncSession, user_id: uuid.UUID, title: str | None) -> Resume:
    if not title:
        count = await session.scalar(
            select(func.count()).select_from(Resume).where(Resume.user_id == user_id)
        )
        title = f"Resume {int(count or 0) + 1}"

    resume = Resume(user_id=user_id, title=title, slug=_make_slug(title))
    session.add(resume)
    await session.flush()

    data = ResumeData(resume_id=resume.id, **_empty_data())
    session.add(data)
    await session.commit()
    await session.refresh(resume)
    return resume


async def list_resumes(session: AsyncSession, user_id: uuid.UUID) -> list[Resume]:
    result = await session.execute(
        select(Resume)
        .where(Resume.user_id == user_id)
        .order_by(Resume.updated_at.desc())
    )
    return list(result.scalars().all())


async def get_resume_detail(
    session: AsyncSession, resume_id: uuid.UUID, user_id: uuid.UUID
) -> ResumeDetail | None:
    result = await session.execute(
        select(Resume, ResumeData)
        .join(ResumeData, Resume.id == ResumeData.resume_id, isouter=True)
        .where(Resume.id == resume_id, Resume.user_id == user_id)
    )
    row = result.first()
    if row is None:
        return None
    return _detail_from(row[0], row[1])


async def update_resume(
    session: AsyncSession,
    resume_id: uuid.UUID,
    user_id: uuid.UUID,
    payload: ResumeUpdateRequest,
) -> None:
    resume = await _owned_resume(session, resume_id, user_id)
    resume.title = payload.title
    resume.template = payload.template
    resume.density = payload.density
    resume.accent = normalize_accent(payload.accent)
    # Old Node always bumped updated_at on save, even for content-only edits.
    resume.updated_at = utcnow()

    data = await session.get(ResumeData, resume.id)
    if data is None:
        data = ResumeData(resume_id=resume.id, **_empty_data())
        session.add(data)

    for field in DATA_FIELDS:
        setattr(data, field, getattr(payload, field))

    await session.commit()


async def delete_resume(session: AsyncSession, resume_id: uuid.UUID, user_id: uuid.UUID) -> None:
    resume = await _owned_resume(session, resume_id, user_id)
    await session.delete(resume)
    await session.commit()


async def set_resume_visibility(
    session: AsyncSession, resume_id: uuid.UUID, user_id: uuid.UUID, is_public: bool
) -> None:
    resume = await _owned_resume(session, resume_id, user_id)
    resume.is_public = is_public
    await session.commit()


async def get_public_resume(session: AsyncSession, slug: str) -> dict | None:
    result = await session.execute(
        select(Resume, ResumeData)
        .join(ResumeData, Resume.id == ResumeData.resume_id)
        .where(Resume.slug == slug, Resume.is_public.is_(True))
    )
    row = result.first()
    if row is None:
        return None
    resume, data = row
    return {"title": resume.title, **_data_from(data)}
