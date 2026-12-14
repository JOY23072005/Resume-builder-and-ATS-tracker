import re

from app.schemas.parsed_document import ParsedDocument
from app.services.parsers.base_parser import BaseParser
from app.services.parsers.section_parser import detect_sections


class LatexParser(BaseParser):
    def parse(self, content: bytes) -> ParsedDocument:
        text = content.decode("utf-8", errors="replace")

        match = re.search(r"\\begin\{document\}(.*?)\\end\{document\}", text, re.DOTALL)
        if match:
            text = match.group(1)

        text = re.sub(r"%.*", "", text)
        # Keep command contents while dropping command names and optional args.
        text = re.sub(r"\\[a-zA-Z]+\*?", " ", text)
        text = re.sub(r"\[[^\]]*\]", "", text)
        text = text.replace("{", " ").replace("}", " ")
        text = text.replace("\\%", "%").replace("\\&", "&").replace("\\_", "_")
        # Normalise horizontal whitespace but preserve line breaks so headings
        # on their own line remain detectable.
        text = re.sub(r"[ \t]+", " ", text)
        text = "\n".join(line.strip() for line in text.splitlines() if line.strip())

        return ParsedDocument(
            text=text,
            metadata={"format": "tex"},
            sections=detect_sections(text),
        )
