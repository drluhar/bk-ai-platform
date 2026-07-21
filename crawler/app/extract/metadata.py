"""MetadataExtractor: extracts title, canonical URL, doc type, language,
dates, tags, and author from a cleaned page."""
from __future__ import annotations

from bs4 import BeautifulSoup, Tag

from app.utils.hashing import sha256_text


class MetadataExtractor:
    def extract_title(self, soup: BeautifulSoup, main: Tag) -> str | None:
        h1 = main.find("h1") or soup.find("h1")
        if h1:
            return h1.get_text(strip=True)
        if soup.title:
            return soup.title.get_text(strip=True)
        return None

    def extract_language_code(self, soup: BeautifulSoup, default: str = "en") -> str:
        html_tag = soup.find("html")
        if html_tag and html_tag.get("lang"):
            return html_tag["lang"].split("-")[0].lower()
        return default

    def extract_canonical_url(self, soup: BeautifulSoup, fallback_url: str) -> str:
        link = soup.find("link", rel="canonical")
        if link and link.get("href"):
            return link["href"]
        return fallback_url

    def content_hash(self, cleaned_text: str) -> str:
        return sha256_text(cleaned_text)
