"""SiteAdapter base class: defines source-specific selectors and metadata
rules. One adapter per site keeps this logic declarative rather than
spreading conditionals through the core pipeline."""
from __future__ import annotations

from datetime import date
from typing import Protocol

from bs4 import BeautifulSoup, Tag


class SiteAdapter(Protocol):
    source_name: str
    allowed_domains: list[str]
    main_content_selector: str | None

    def is_content_url(self, url: str) -> bool: ...
    def normalize_url(self, url: str) -> str: ...
    def extract_main_html(self, soup: BeautifulSoup) -> Tag: ...
    def extract_title(self, soup: BeautifulSoup, main: Tag) -> str | None: ...
    def extract_doc_type(self, url: str, soup: BeautifulSoup) -> str: ...
    def extract_language_code(self, url: str, soup: BeautifulSoup) -> str: ...
    def extract_murli_fields(self, url: str, soup: BeautifulSoup) -> dict: ...
    def extract_author(self, soup: BeautifulSoup) -> str | None: ...
    def extract_tags(self, soup: BeautifulSoup) -> list[str]: ...


class BaseSiteAdapter:
    """Concrete default implementation that adapters can override piecemeal."""

    source_name: str = "unknown"
    allowed_domains: list[str] = []
    main_content_selector: str | None = None

    def is_content_url(self, url: str) -> bool:
        from app.crawler.url_filters import is_default_ignored

        return not is_default_ignored(url)

    def normalize_url(self, url: str) -> str:
        from app.utils.urls import normalize_url as _normalize

        base_url = f"https://{self.allowed_domains[0]}" if self.allowed_domains else url
        return _normalize(base_url, url)

    def extract_main_html(self, soup: BeautifulSoup) -> Tag:
        from app.extract.html_cleaner import extract_main_html as _extract_main

        return _extract_main(soup, self.main_content_selector)

    def extract_title(self, soup: BeautifulSoup, main: Tag) -> str | None:
        from app.extract.metadata import MetadataExtractor

        return MetadataExtractor().extract_title(soup, main)

    def extract_doc_type(self, url: str, soup: BeautifulSoup) -> str:
        return "article"

    def extract_language_code(self, url: str, soup: BeautifulSoup) -> str:
        from app.extract.metadata import MetadataExtractor

        return MetadataExtractor().extract_language_code(soup)

    def extract_murli_fields(self, url: str, soup: BeautifulSoup) -> dict:
        return {"murli_type": None, "murli_date": None}

    def extract_author(self, soup: BeautifulSoup) -> str | None:
        return None

    def extract_tags(self, soup: BeautifulSoup) -> list[str]:
        return []
