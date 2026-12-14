"""HTML -> PDF rendering (no browser, no queue, no worker)."""

from app.services.pdf.renderer import render_html_to_pdf
from app.services.pdf.service import render_resume_pdf
from app.services.pdf.templates import render_resume_html

__all__ = ["render_html_to_pdf", "render_resume_html", "render_resume_pdf"]
