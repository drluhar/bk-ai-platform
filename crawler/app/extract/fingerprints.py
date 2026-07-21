"""Lightweight content fingerprinting used for duplicate/near-duplicate
detection across pilot pages (e.g. print vs. normal page variants)."""
from __future__ import annotations

import re

from app.utils.hashing import sha256_text

_NON_ALNUM_RE = re.compile(r"[^a-z0-9]+")


def normalized_fingerprint(text: str) -> str:
    normalized = _NON_ALNUM_RE.sub(" ", text.lower()).strip()
    return sha256_text(normalized)
