import pymupdf

from app.schemas.parsed_document import ParsedDocument
from app.services.parsers.base_parser import BaseParser
from app.services.parsers.section_parser import detect_sections


class PdfParser(BaseParser):
    def parse(self, content: bytes) -> ParsedDocument:
        doc = pymupdf.open(stream=content, filetype="pdf")
        try:
            text = "".join(page.get_text() for page in doc)
            pages = len(doc)
        finally:
            doc.close()

        return ParsedDocument(
            text=text,
            metadata={"pages": pages, "format": "pdf"},
            sections=detect_sections(text),
        )
