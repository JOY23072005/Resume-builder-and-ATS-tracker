from abc import ABC, abstractmethod

from app.schemas.parsed_document import ParsedDocument


class BaseParser(ABC):
    @abstractmethod
    def parse(self, content: bytes) -> ParsedDocument:
        """Parse raw file bytes into a parsed document."""
