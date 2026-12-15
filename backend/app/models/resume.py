import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text, Uuid, false, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, JSONType

# Matches the default stored on resume_data.section_order in the live database.
DEFAULT_SECTION_ORDER: list[dict[str, object]] = [
    {"id": "experience", "visible": True},
    {"id": "projects", "visible": True},
    {"id": "education", "visible": True},
    {"id": "skills", "visible": True},
    {"id": "achievements", "visible": True},
]

_SECTION_ORDER_SQL = (
    "'[{\"id\": \"experience\", \"visible\": true}, "
    "{\"id\": \"projects\", \"visible\": true}, "
    "{\"id\": \"education\", \"visible\": true}, "
    "{\"id\": \"skills\", \"visible\": true}, "
    "{\"id\": \"achievements\", \"visible\": true}]'"
)


def default_section_order() -> list[dict[str, object]]:
    return [dict(item) for item in DEFAULT_SECTION_ORDER]


class Resume(Base):
    __tablename__ = "resumes"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True
    )
    title: Mapped[str] = mapped_column(Text, nullable=False)
    slug: Mapped[str | None] = mapped_column(Text, unique=True, nullable=True)
    template: Mapped[str | None] = mapped_column(
        Text, nullable=True, default="classic", server_default=text("'classic'")
    )
    density: Mapped[str | None] = mapped_column(
        String(20), nullable=True, default="comfortable", server_default=text("'comfortable'")
    )
    accent: Mapped[str | None] = mapped_column(
        String(20), nullable=True, default="blue", server_default=text("'blue'")
    )
    is_public: Mapped[bool | None] = mapped_column(
        Boolean, nullable=True, default=False, server_default=false()
    )
    created_at: Mapped[datetime | None] = mapped_column(
        DateTime(), nullable=True, server_default=func.now()
    )
    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(), nullable=True, server_default=func.now(), onupdate=func.now()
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
    basics: Mapped[dict[str, Any] | None] = mapped_column(
        JSONType, nullable=True, default=dict, server_default=text("'{}'")
    )
    education: Mapped[list[Any] | None] = mapped_column(
        JSONType, nullable=True, default=list, server_default=text("'[]'")
    )
    experience: Mapped[list[Any] | None] = mapped_column(
        JSONType, nullable=True, default=list, server_default=text("'[]'")
    )
    projects: Mapped[list[Any] | None] = mapped_column(
        JSONType, nullable=True, default=list, server_default=text("'[]'")
    )
    skills: Mapped[list[Any] | None] = mapped_column(
        JSONType, nullable=True, default=list, server_default=text("'[]'")
    )
    achievements: Mapped[list[Any] | None] = mapped_column(
        JSONType, nullable=True, default=list, server_default=text("'[]'")
    )
    section_order: Mapped[list[Any] | None] = mapped_column(
        JSONType,
        nullable=True,
        default=default_section_order,
        server_default=text(_SECTION_ORDER_SQL),
    )

    resume = relationship("Resume", back_populates="data")
