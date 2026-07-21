from __future__ import annotations

from datetime import date

from dateutil import parser as date_parser


def try_parse_date(text: str | None) -> date | None:
    """Best-effort Murli date parsing. Adapters should call this with a
    narrowed string (e.g. text near a 'Date:' label) rather than a whole page,
    to avoid false positives."""
    if not text:
        return None
    try:
        return date_parser.parse(text, fuzzy=True).date()
    except (ValueError, OverflowError):
        return None
