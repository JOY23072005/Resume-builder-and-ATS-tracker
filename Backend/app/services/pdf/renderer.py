"""HTML -> PDF engine selection.

Prefers WeasyPrint (full CSS support, requires Pango/HarfBuzz) and falls back to
xhtml2pdf on hosts without those native libraries (e.g. local Windows dev).
Both produce PDF bytes in memory; nothing is written to disk.
"""

import io
import logging

logger = logging.getLogger(__name__)


_UNSET = object()
_WEASYPRINT_HTML: object = _UNSET


def _load_weasyprint():
    """Resolve the WeasyPrint HTML class once per process (or None)."""
    global _WEASYPRINT_HTML
    if _WEASYPRINT_HTML is not _UNSET:
        return _WEASYPRINT_HTML

    try:
        from weasyprint import HTML  # type: ignore

        _WEASYPRINT_HTML = HTML
    except Exception as exc:  # native library missing
        logger.info("WeasyPrint unavailable (%s); falling back to xhtml2pdf", exc)
        _WEASYPRINT_HTML = None
    return _WEASYPRINT_HTML


def render_html_to_pdf(html: str, base_url: str = "", engine: str = "auto") -> bytes:
    engine = (engine or "auto").lower()

    if engine in ("auto", "weasyprint"):
        weasyprint_html = _load_weasyprint()
        if weasyprint_html is not None:
            pdf = weasyprint_html(string=html, base_url=base_url or None).write_pdf()
            if engine == "weasyprint":
                return bytes(pdf)
            if pdf:
                return bytes(pdf)
        elif engine == "weasyprint":
            raise RuntimeError("WeasyPrint is not available on this host")

    from xhtml2pdf import pisa  # local import keeps startup fast

    buffer = io.BytesIO()
    result = pisa.CreatePDF(io.StringIO(html), dest=buffer)
    if result.err:
        raise RuntimeError("xhtml2pdf failed to render the resume")
    return buffer.getvalue()
