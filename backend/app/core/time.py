"""Time helpers matching the database timestamp columns."""

from datetime import datetime, timezone


def utcnow() -> datetime:
    """Naive UTC timestamp for the `timestamp without time zone` columns in Aiven."""
    return datetime.now(timezone.utc).replace(tzinfo=None)
