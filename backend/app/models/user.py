import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Text, Uuid, false, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    email: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    password_hash: Mapped[str | None] = mapped_column(Text, nullable=True)
    avatar_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    google_id: Mapped[str | None] = mapped_column(Text, unique=True, nullable=True)
    is_verified: Mapped[bool | None] = mapped_column(
        Boolean, nullable=True, default=False, server_default=false()
    )
    verified_at: Mapped[datetime | None] = mapped_column(DateTime(), nullable=True)
    created_at: Mapped[datetime | None] = mapped_column(
        DateTime(), nullable=True, server_default=func.now()
    )

    resumes = relationship("Resume", back_populates="user", cascade="all, delete-orphan")
