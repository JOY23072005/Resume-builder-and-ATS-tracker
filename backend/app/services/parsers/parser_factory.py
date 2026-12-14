from pathlib import Path

from app.services.parsers.base_parser import BaseParser
from app.services.parsers.docx_parser import DocxParser
from app.services.parsers.latex_parser import LatexParser
from app.services.parsers.pdf_parser import PdfParser

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".tex"}


class ParserFactory:
    @staticmethod
    def get_parser(filename: str) -> BaseParser:
        extension = Path(filename or "").suffix.lower()
        if extension == ".pdf":
            return PdfParser()
        if extension == ".docx":
            return DocxParser()
        if extension == ".tex":
            return LatexParser()
        raise ValueError("Unsupported file type.")
