import io

import pymupdf
import pytest
from docx import Document

from app.services.parsers import ParserFactory
from app.services.parsers.docx_parser import DocxParser
from app.services.parsers.latex_parser import LatexParser
from app.services.parsers.pdf_parser import PdfParser


def _sample_pdf() -> bytes:
    doc = pymupdf.open()
    page = doc.new_page()
    lines = [
        "JANE DOE",
        "jane@example.com",
        "SUMMARY",
        "Backend engineer.",
        "EXPERIENCE",
        "Software Engineer at Acme Corp",
        "Built APIs",
        "EDUCATION",
        "B.Tech from IIT Delhi",
        "SKILLS",
        "Python, FastAPI",
    ]
    y = 72
    for line in lines:
        page.insert_text((72, y), line, fontsize=11)
        y += 18
    content = doc.tobytes()
    doc.close()
    return content


def test_pdf_parser_detects_sections():
    document = PdfParser().parse(_sample_pdf())

    assert "JANE DOE" in document.text
    assert document.metadata["format"] == "pdf"
    titles = [section.title for section in document.sections]
    assert titles[0] == "header"
    assert "summary" in titles
    assert "experience" in titles
    assert "education" in titles
    assert "skills" in titles

    experience = next(section for section in document.sections if section.title == "experience")
    assert any("Acme" in line for line in experience.content)


def test_docx_parser_detects_sections():
    doc = Document()
    for line in ["Jane Doe", "PROJECTS", "Resume Builder", "SKILLS", "Python"]:
        doc.add_paragraph(line)
    buffer = io.BytesIO()
    doc.save(buffer)

    document = DocxParser().parse(buffer.getvalue())
    titles = [section.title for section in document.sections]
    assert "projects" in titles
    assert "skills" in titles


def test_latex_parser_strips_commands_but_keeps_text():
    latex = rb"""
    \documentclass{article}
    \begin{document}
    Jane Doe
    \section*{EXPERIENCE}
    Software Engineer at Acme
    \textbf{SKILLS}
    Python, FastAPI
    \end{document}
    """
    document = LatexParser().parse(latex)

    assert "{" not in document.text
    assert "documentclass" not in document.text
    assert "EXPERIENCE" in document.text
    titles = [section.title for section in document.sections]
    assert "experience" in titles
    assert "skills" in titles


def test_parser_factory_rejects_unknown_types():
    with pytest.raises(ValueError):
        ParserFactory.get_parser("resume.txt")
