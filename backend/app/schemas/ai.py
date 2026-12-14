"""Request/response models for the AI endpoints."""

import uuid

from pydantic import BaseModel, Field

from app.schemas.parsed_document import ParsedDocument


class JobDescriptionRequest(BaseModel):
    text: str = Field(min_length=1, max_length=20_000)


class AtsScoreRequest(JobDescriptionRequest):
    resume_id: uuid.UUID


class SuggestRequest(BaseModel):
    resume_id: uuid.UUID
    section: str = Field(default="experience")
    job_description: str | None = Field(default=None, max_length=20_000)


class SummaryRequest(BaseModel):
    resume_id: uuid.UUID
    job_description: str | None = Field(default=None, max_length=20_000)


class AtsScoreResponse(BaseModel):
    score: int
    matched_keywords: list[str] = Field(default_factory=list)
    missing_keywords: list[str] = Field(default_factory=list)
    suggestions: list[str] = Field(default_factory=list)


class SuggestionResponse(BaseModel):
    section: str
    suggestions: list[str] = Field(default_factory=list)


class SummaryResponse(BaseModel):
    summary: str


class JobDescription(BaseModel):
    title: str | None = None
    company: str | None = None
    requirements: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)


class ParseResumeResponse(BaseModel):
    success: bool = True
    documentType: str = "resume"
    format: str
    parsedDocument: ParsedDocument
