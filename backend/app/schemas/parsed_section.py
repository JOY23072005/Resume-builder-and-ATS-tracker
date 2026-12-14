from pydantic import BaseModel, Field


class ParsedSection(BaseModel):
    title: str
    content: list[str] = Field(default_factory=list)
