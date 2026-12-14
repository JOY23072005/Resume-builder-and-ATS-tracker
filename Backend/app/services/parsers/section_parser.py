"""Split plain resume text into titled sections."""

from app.schemas.parsed_section import ParsedSection
from app.services.parsers.heading_matcher import match_heading


def detect_sections(text: str) -> list[ParsedSection]:
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    sections: list[ParsedSection] = []
    current_title = "header"
    current_content: list[str] = []

    for line in lines:
        heading, remainder = match_heading(line)
        if heading:
            if current_content:
                sections.append(
                    ParsedSection(title=current_title, content=current_content.copy())
                )
            current_title = heading
            current_content = []
            if remainder:
                current_content.append(remainder)
        else:
            current_content.append(line)

    if current_content:
        sections.append(ParsedSection(title=current_title, content=current_content.copy()))

    return sections
