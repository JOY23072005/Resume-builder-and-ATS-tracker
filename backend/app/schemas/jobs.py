"""Response models for profile-aware job matching."""

from pydantic import BaseModel, Field


class JobListing(BaseModel):
    id: str
    title: str
    company: str
    location: str | None = None
    remote: bool = False
    url: str
    tags: list[str] = Field(default_factory=list)
    description: str = ""
    salary: str | None = None
    posted_at: str | None = None
    source: str = ""
    logo: str | None = None
    match_score: int = 0
    matched_skills: list[str] = Field(default_factory=list)


class JobMatchResponse(BaseModel):
    jobs: list[JobListing] = Field(default_factory=list)
    source: str = "curated"
    profile_keywords: list[str] = Field(default_factory=list)
