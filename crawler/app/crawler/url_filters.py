"""Shared URL classification helpers.

Only queue pages that are likely content pages — not tag archives, search
pages, login pages, media-only pages, or duplicate print versions. Adapters
can extend these defaults with site-specific rules via SiteAdapter.is_content_url.
"""
from __future__ import annotations

import re

_DEFAULT_IGNORE_PATTERNS = [
    r"/search",
    r"/login",
    r"/tag/",
    r"/category/",
    r"/wp-admin",
    r"\.(jpg|jpeg|png|gif|svg|pdf|zip|mp3|mp4)$",
    r"print=1",
]

_ignore_re = re.compile("|".join(_DEFAULT_IGNORE_PATTERNS), re.IGNORECASE)


def is_default_ignored(url: str) -> bool:
    return bool(_ignore_re.search(url))
