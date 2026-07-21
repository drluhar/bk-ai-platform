from __future__ import annotations

import re

_WHITESPACE_RE = re.compile(r"[ \t\u00a0]+")
_BLANK_LINES_RE = re.compile(r"\n{3,}")


def collapse_whitespace(text: str) -> str:
    text = _WHITESPACE_RE.sub(" ", text)
    text = _BLANK_LINES_RE.sub("\n\n", text)
    return text.strip()


def is_junk_paragraph(text: str, min_chars: int = 20) -> bool:
    """Filter obvious boilerplate/empty fragments before they become rows."""
    stripped = text.strip()
    if len(stripped) < min_chars:
        return True
    lowered = stripped.lower()
    junk_markers = ("cookie", "all rights reserved", "share on", "subscribe now", "click here")
    return any(marker in lowered for marker in junk_markers)


def estimate_tokens(text: str) -> int:
    """Cheap token estimate (~4 chars/token) — good enough for chunk sizing
    without pulling in a tokenizer dependency at ingestion time."""
    return max(1, len(text) // 4)
