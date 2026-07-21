from __future__ import annotations

from urllib.parse import urldefrag, urljoin, urlparse, urlunparse


def normalize_url(base_url: str, url: str) -> str:
    """Resolve relative URLs, strip fragments, and drop trailing slashes
    (except root) so the frontier dedupes consistently."""
    absolute = urljoin(base_url, url)
    absolute, _fragment = urldefrag(absolute)
    parsed = urlparse(absolute)
    path = parsed.path.rstrip("/") or "/"
    return urlunparse((parsed.scheme, parsed.netloc.lower(), path, "", parsed.query, ""))


def same_domain(url: str, allowed_domains: list[str]) -> bool:
    host = urlparse(url).netloc.lower()
    return any(host == d or host.endswith(f".{d}") for d in allowed_domains)


def external_id_from_url(url: str) -> str:
    """Stable identifier derived from the URL path, used for the
    (source_id, external_id) upsert key."""
    path = urlparse(url).path.strip("/")
    return path or "index"
