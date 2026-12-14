"""Request/response models for resume CRUD."""

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ResumeCreateRequest(BaseModel):
    title: str | None = None


class ResumeUpdateRequest(BaseModel):
    title: str = Field(min_length=1)
    template: str = "classic"
    density: str = "comfortable"
    basics: dict[str, Any] = Field(default_factory=dict)
    education: list[Any] = Field(default_factory=list)
    experience: list[Any] = Field(default_factory=list)
    projects: list[Any] = Field(default_factory=list)
    skills: list[Any] = Field(default_factory=list)
    achievements: list[Any] = Field(default_factory=list)
    section_order: list[Any] = Field(default_factory=list)


class ResumeVisibilityRequest(BaseModel):
    is_public: bool


class ResumeSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    template: str
    updated_at: datetime | None = None


class ResumeRecord(ResumeSummary):
    model_config = ConfigDict(from_attributes=True)

    user_id: uuid.UUID | None = None
    slug: str | None = None
    density: str
    is_public: bool
    created_at: datetime | None = None


class ResumeDetail(BaseModel):
    id: uuid.UUID
    title: str
    template: str
    density: str
    basics: dict[str, Any] = Field(default_factory=dict)
    education: list[Any] = Field(default_factory=list)
    experience: list[Any] = Field(default_factory=list)
    projects: list[Any] = Field(default_factory=list)
    skills: list[Any] = Field(default_factory=list)
    achievements: list[Any] = Field(default_factory=list)
    section_order: list[Any] = Field(default_factory=list)


class PublicResume(BaseModel):
    title: str
    basics: dict[str, Any] = Field(default_factory=dict)
    education: list[Any] = Field(default_factory=list)
    experience: list[Any] = Field(default_factory=list)
    projects: list[Any] = Field(default_factory=list)
    skills: list[Any] = Field(default_factory=list)
    achievements: list[Any] = Field(default_factory=list)
    section_order: list[Any] = Field(default_factory=list)
