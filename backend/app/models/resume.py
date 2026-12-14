import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, JSONType


class Resume(Base):
    __tablename__ = "resumes"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    template: Mapped[str] = mapped_column(String(50), nullable=False, default="classic")
    density: Mapped[str] = mapped_column(String(50), nullable=False, default="comfortable")
    is_public: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    user = relationship("User", back_populates="resumes")
    data = relationship(
        "ResumeData",
        back_populates="resume",
        uselist=False,
        cascade="all, delete-orphan",
        single_parent=True,
    )


class ResumeData(Base):
    __tablename__ = "resume_data"

    resume_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("resumes.id", ondelete="CASCADE"), primary_key=True
    )
    basics: Mapped[dict[str, Any]] = mapped_column(JSONType, nullable=False, default=dict)
    education: Mapped[list[Any]] = mapped_column(JSONType, nullable=False, default=list)
    experience: Mapped[list[Any]] = mapped_column(JSONType, nullable=False, default=list)
    projects: Mapped[list[Any]] = mapped_column(JSONType, nullable=False, default=list)
    skills: Mapped[list[Any]] = mapped_column(JSONType, nullable=False, default=list)
    achievements: Mapped[list[Any]] = mapped_column(JSONType, nullable=False, default=list)
    section_order: Mapped[list[Any]] = mapped_column(JSONType, nullable=False, default=list)

    resume = relationship("Resume", back_populates="data")
