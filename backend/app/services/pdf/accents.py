"""Accent palette shared by every resume template.

A resume stores one accent id; the templates use it for headings, rules and
links. Hues are muted so they stay readable on paper and on screen, and the
default keeps the original blue.
"""

ACCENTS: dict[str, str] = {
    "ink": "#1f2937",
    "navy": "#1e3a5f",
    "blue": "#2563eb",
    "teal": "#0f766e",
    "green": "#15803d",
    "plum": "#5b21b6",
}

DEFAULT_ACCENT = "blue"


def normalize_accent(accent: str | None) -> str:
    """Map stored/unknown values to the palette, defaulting to blue."""
    name = (accent or "").strip().lower()
    return name if name in ACCENTS else DEFAULT_ACCENT


def get_accent(accent: str | None) -> str:
    """Hex colour for an accent id."""
    return ACCENTS[normalize_accent(accent)]
