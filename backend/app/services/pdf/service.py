"""Resume-specific PDF orchestration."""

from app.core.config import Settings
from app.services.pdf.renderer import render_html_to_pdf
from app.services.pdf.templates import render_resume_html


def render_resume_pdf(resume: dict, settings: Settings, base_url: str = "") -> bytes:
    """Synchronous render used inside a threadpool by the export route."""
    html = render_resume_html(resume)
    return render_html_to_pdf(html, base_url=base_url, engine=settings.pdf_engine)
