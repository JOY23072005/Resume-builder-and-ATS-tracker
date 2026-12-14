import io

from docx import Document

from app.schemas.parsed_document import ParsedDocument
from app.services.parsers.base_parser import BaseParser
from app.services.parsers.section_parser import detect_sections


class DocxParser(BaseParser):
    def parse(self, content: bytes) -> ParsedDocument:
        doc = Document(io.BytesIO(content))
        text = "\n".join(paragraph.text for paragraph in doc.paragraphs)
        return ParsedDocument(
            text=text,
            metadata={"format": "docx"},
            sections=detect_sections(text),
        )
