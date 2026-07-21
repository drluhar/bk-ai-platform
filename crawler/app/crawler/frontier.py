"""UrlFrontier: queue of pending URLs with deduplication by normalized URL."""
from __future__ import annotations

from collections import deque

from app.utils.urls import normalize_url


class UrlFrontier:
    def __init__(self, base_url: str) -> None:
        self.base_url = base_url
        self._queue: deque[str] = deque()
        self._seen: set[str] = set()

    def add(self, url: str) -> bool:
        normalized = normalize_url(self.base_url, url)
        if normalized in self._seen:
            return False
        self._seen.add(normalized)
        self._queue.append(normalized)
        return True

    def add_many(self, urls: list[str]) -> int:
        return sum(1 for url in urls if self.add(url))

    def pop(self) -> str | None:
        return self._queue.popleft() if self._queue else None

    def __len__(self) -> int:
        return len(self._queue)

    @property
    def discovered_count(self) -> int:
        return len(self._seen)
