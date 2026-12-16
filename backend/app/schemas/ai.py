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


class ReviewRequest(JobDescriptionRequest):
    resume_id: uuid.UUID
    # Optional unsaved draft so scoring reflects edits newer than the last autosave.
    resume: dict | None = None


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


class JobTitleMatch(BaseModel):
    matched: bool = False
    current: str = ""
    expected: str = ""
    note: str = ""


class EducationMatch(BaseModel):
    matched: bool = False
    current: str = ""
    expected: str = ""
    note: str = ""


class HardSkillsMatch(BaseModel):
    matched: bool = False
    matched_keywords: list[str] = Field(default_factory=list)
    missing_keywords: list[str] = Field(default_factory=list)


class ResumeFix(BaseModel):
    id: str
    section: str
    section_label: str
    item_index: int | None = None
    field: str
    point_index: int | None = None
    label: str
    original: str
    suggestion: str
    reason: str = ""
    boost: int = 0


class ReviewResponse(BaseModel):
    score: int
    summary: str = ""
    job_title: JobTitleMatch = Field(default_factory=JobTitleMatch)
    education: EducationMatch = Field(default_factory=EducationMatch)
    skills: HardSkillsMatch = Field(default_factory=HardSkillsMatch)
    fixes: list[ResumeFix] = Field(default_factory=list)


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
