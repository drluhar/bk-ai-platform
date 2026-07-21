from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class FetchedPage:
    url: str
    final_url: str
    status_code: int
    html: str | None
    headers: dict[str, str] = field(default_factory=dict)
    fetched_at: datetime | None = None
    error: str | None = None

    @property
    def ok(self) -> bool:
        return self.error is None and self.status_code == 200 and bool(self.html)


@dataclass
class CrawlRunResult:
    crawl_run_id: int
    source_name: str
    pages_discovered: int
    pages_fetched: int
    pages_extracted: int
    pages_failed: int
    status: str
