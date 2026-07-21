"""BKDRLuharAdapter: title extraction, main-content targeting, Murli date
parsing, and ignore rules for bkdrluhar.com.

Selectors below are best-effort starting points — validate and adjust
against real pilot pages (see docs/pilot_review_checklist in README) before
scaling past the 50-100 page pilot.
"""
from __future__ import annotations

import re
from urllib.parse import urlparse

from bs4 import BeautifulSoup, Tag

from app.sites.base import BaseSiteAdapter
from app.utils.dates import try_parse_date

_MURLI_DATE_RE = re.compile(r"\b(\d{1,2}[-./]\d{1,2}[-./]\d{2,4})\b")


class BKDRLuharAdapter(BaseSiteAdapter):
    source_name = "bkdrluhar.com"
    allowed_domains = ["bkdrluhar.com"]
    # TODO: confirm against real pages during the pilot review.
    main_content_selector = "article, .entry-content, #content"

    def extract_doc_type(self, url: str, soup: BeautifulSoup) -> str:
        # Check the path only -- matching against the whole URL would false
        # -positive on this very domain ("bkdrluhar.com" itself doesn't
        # contain "murli", but always guard the same way as babamurli.com).
        path = urlparse(url).path.lower()
        if "murli" in path:
            return "murli"
        return "article"

    def extract_murli_fields(self, url: str, soup: BeautifulSoup) -> dict:
        if self.extract_doc_type(url, soup) != "murli":
            return {"murli_type": None, "murli_date": None}

        text = soup.get_text(" ", strip=True)
        match = _MURLI_DATE_RE.search(text)
        murli_date = try_parse_date(match.group(1)) if match else None

        murli_type = None
        lowered = text.lower()
        if "avyakt" in lowered:
            murli_type = "avyakt"
        elif "sakar" in lowered:
            murli_type = "sakar"

        return {"murli_type": murli_type, "murli_date": murli_date}

    def extract_tags(self, soup: BeautifulSoup) -> list[str]:
        tag_nodes = soup.select("a[rel='tag'], .tags a, .post-tags a")
        return sorted({node.get_text(strip=True) for node in tag_nodes if node.get_text(strip=True)})
