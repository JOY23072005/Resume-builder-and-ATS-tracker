"""Jinja2 environment and HTML rendering for resume templates."""

from datetime import datetime
from pathlib import Path
from urllib.parse import quote

from jinja2 import Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup, escape

from app.services.pdf.accents import get_accent
from app.services.pdf.layout_presets import DEFAULT_SECTION_ORDER, get_layout

TEMPLATE_DIR = Path(__file__).resolve().parents[2] / "templates" / "resume"

_DATE_FORMATS = ("%Y-%m-%d", "%Y-%m", "%Y", "%b %Y", "%B %Y", "%d/%m/%Y", "%m/%d/%Y")


def format_date(value: object) -> str:
    if not value:
        return "Present"
    if isinstance(value, datetime):
        return value.strftime("%b %Y")

    text = str(value).strip()
    candidate = text.replace("Z", "+00:00") if text.endswith("Z") else text
    try:
        parsed = datetime.fromisoformat(candidate)
    except ValueError:
        parsed = None
        for fmt in _DATE_FORMATS:
            try:
                parsed = datetime.strptime(text, fmt)
                break
            except ValueError:
                continue
    if parsed is None:
        return text
    return parsed.strftime("%b %Y")


def safe_url(value: object) -> str:
    text = "" if value is None else str(value).strip()
    if not text:
        return ""
    if text.lower().startswith(("http://", "https://")):
        return text
    if text.lower().startswith(("mailto:", "tel:")):
        return text
    return f"https://{text}"


def nl2br(value: object) -> Markup:
    if value is None:
        return Markup("")
    return Markup("<br>".join(str(escape(str(value))).splitlines()))


_TEMPLATE_FILES = {
    "classic": "classic.html",
    "modern": "modern.html",
    "minimal": "minimal.html",
}


def _template_filename(template: str | None) -> str:
    name = (template or "classic").lower()
    return _TEMPLATE_FILES.get(name, _TEMPLATE_FILES["classic"])


def get_environment() -> Environment:
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATE_DIR)),
        autoescape=select_autoescape(["html", "xml"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["format_date"] = format_date
    env.filters["safe_url"] = safe_url
    env.filters["nl2br"] = nl2br
    return env


def render_resume_html(resume: dict) -> str:
    """Render a resume detail dict (or public resume dict) to a printable HTML string."""
    env = get_environment()
    template_name = _template_filename(resume.get("template"))
    template = env.get_template(template_name)

    layout = dict(get_layout(resume.get("density")))
    accent = get_accent(resume.get("accent"))
    layout["accent_color"] = accent
    layout["link_color"] = accent
    section_order = resume.get("section_order") or DEFAULT_SECTION_ORDER

    return template.render(
        layout=layout,
        basics=resume.get("basics") or {},
        education=resume.get("education") or [],
        experience=resume.get("experience") or [],
        projects=resume.get("projects") or [],
        skills=resume.get("skills") or [],
        achievements=resume.get("achievements") or [],
        section_order=section_order,
        default_section_order=DEFAULT_SECTION_ORDER,
    )


def pdf_filename(title: str | None) -> str:
    cleaned = "".join(ch if ch.isalnum() or ch in (" ", "-", "_") else "" for ch in (title or "resume"))
    cleaned = cleaned.strip().replace(" ", "_") or "resume"
    return f"{quote(cleaned)}.pdf"
