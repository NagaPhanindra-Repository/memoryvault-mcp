"""Time and date utilities."""

from datetime import datetime, timezone
from typing import Optional


def now_utc() -> datetime:
    """Get current UTC timestamp."""
    return datetime.now(timezone.utc)


def parse_iso_date(date_str: str) -> Optional[datetime]:
    """Parse ISO format date string."""
    try:
        return datetime.fromisoformat(date_str.replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        return None


def format_iso_date(dt: datetime) -> str:
    """Format datetime to ISO string."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.isoformat()


def date_to_string(dt: Optional[datetime]) -> Optional[str]:
    """Convert datetime to string, handling None."""
    return format_iso_date(dt) if dt else None
