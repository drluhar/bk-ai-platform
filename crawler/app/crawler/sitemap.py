"""SitemapLoader: reads sitemap XML where available."""
from __future__ import annotations

import httpx
from bs4 import BeautifulSoup

from app.logging import get_logger

logger = get_logger(component="SitemapLoader")


class SitemapLoader:
    def __init__(self, timeout_seconds: float = 15) -> None:
        self._timeout = timeout_seconds

    def load(self, sitemap_url: str) -> list[str]:
        try:
            response = httpx.get(sitemap_url, timeout=self._timeout, follow_redirects=True)
            response.raise_for_status()
        except httpx.HTTPError as exc:
            logger.info("sitemap_unavailable", sitemap_url=sitemap_url, error=str(exc))
            return []

        soup = BeautifulSoup(response.text, "xml")
        urls = [loc.get_text(strip=True) for loc in soup.find_all("loc")]
        return urls
