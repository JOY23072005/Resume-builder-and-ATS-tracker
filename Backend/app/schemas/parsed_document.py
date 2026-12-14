"""Models describing a parsed resume document."""

from pydantic import BaseModel, Field

from app.schemas.parsed_section import ParsedSection


class ParsedDocument(BaseModel):
    text: str
    metadata: dict = Field(default_factory=dict)
    sections: list[ParsedSection] = Field(default_factory=list)
