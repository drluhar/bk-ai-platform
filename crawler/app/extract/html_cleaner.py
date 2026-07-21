"""HtmlCleaner: removes scripts, menus, widgets, repeated footers, and
unnecessary markup before extraction. For static BK sites, getting
extract_main_html() right accounts for most of the extraction quality."""
from __future__ import annotations

from bs4 import BeautifulSoup, Tag

_STRIP_TAGS = ["script", "style", "noscript", "iframe", "svg", "form"]
_STRIP_SELECTORS = [
    "nav",
    "header",
    "footer",
    ".menu",
    ".navbar",
    ".sidebar",
    ".widget",
    ".share-buttons",
    ".comments",
    ".cookie-banner",
    ".breadcrumbs",
]


def parse_html(html: str) -> BeautifulSoup:
    return BeautifulSoup(html, "lxml")


def strip_boilerplate(soup: BeautifulSoup) -> BeautifulSoup:
    for tag_name in _STRIP_TAGS:
        for tag in soup.find_all(tag_name):
            tag.decompose()
    for selector in _STRIP_SELECTORS:
        for tag in soup.select(selector):
            tag.decompose()
    return soup


def extract_main_html(soup: BeautifulSoup, main_selector: str | None = None) -> Tag:
    """Isolate the main-content node. Site adapters should supply
    main_selector (their best CSS selector); this falls back to <main>,
    <article>, or the largest text-bearing <div> as a last resort."""
    if main_selector:
        node = soup.select_one(main_selector)
        if node is not None:
            return node

    for fallback in ("main", "article"):
        node = soup.find(fallback)
        if node is not None:
            return node

    candidates = soup.find_all("div")
    if not candidates:
        return soup
    return max(candidates, key=lambda tag: len(tag.get_text(strip=True)))
