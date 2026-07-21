"""BabamurliAdapter placeholder.

Follows the same pattern as BKDRLuharAdapter. Selectors are intentionally
left as TODOs — validate against real babamurli.com pages before the pilot,
since Murli date/type parsing is the highest-value adapter logic to get right.
"""
from __future__ import annotations

from urllib.parse import urlparse

from bs4 import BeautifulSoup

from app.sites.base import BaseSiteAdapter


class BabamurliAdapter(BaseSiteAdapter):
    source_name = "babamurli.com"
    allowed_domains = ["babamurli.com"]
    # TODO: confirm the real main-content selector during the pilot review.
    main_content_selector = "article, .post-content, #content"

    def extract_doc_type(self, url: str, soup: BeautifulSoup) -> str:
        # Check the path only -- the domain itself ("babamurli.com")
        # contains "murli", so matching against the full URL would
        # misclassify every page on this site as a murli.
        path = urlparse(url).path.lower()
        return "murli" if "murli" in path else "article"

    def extract_murli_fields(self, url: str, soup: BeautifulSoup) -> dict:
        # TODO: implement real date/type parsing once selectors are confirmed
        # against live pages, following the pattern in BKDRLuharAdapter.
        return {"murli_type": None, "murli_date": None}
