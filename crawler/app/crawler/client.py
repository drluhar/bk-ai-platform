"""HttpFetcher: wraps httpx with retries, timeouts, headers, and rate limiting."""
from __future__ import annotations

import time
from datetime import datetime, timezone

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from app.config import settings
from app.logging import get_logger
from app.schemas.crawl import FetchedPage

logger = get_logger(component="HttpFetcher")


class HttpFetcher:
    def __init__(
        self,
        timeout_seconds: float = settings.http_timeout_seconds,
        max_retries: int = settings.http_max_retries,
        crawl_delay_seconds: float = settings.crawl_delay_seconds,
        user_agent: str = settings.user_agent,
    ) -> None:
        self.crawl_delay_seconds = crawl_delay_seconds
        self._client = httpx.Client(
            timeout=timeout_seconds,
            headers={"User-Agent": user_agent},
            follow_redirects=True,
        )
        self._max_retries = max_retries

    def fetch(self, url: str) -> FetchedPage:
        try:
            response = self._retrying_get(url)
        except httpx.HTTPError as exc:
            logger.warning("fetch_failed", url=url, error=str(exc))
            return FetchedPage(
                url=url,
                final_url=url,
                status_code=0,
                html=None,
                error=str(exc),
                fetched_at=datetime.now(timezone.utc),
            )
        finally:
            time.sleep(self.crawl_delay_seconds)

        return FetchedPage(
            url=url,
            final_url=str(response.url),
            status_code=response.status_code,
            html=response.text if response.status_code == 200 else None,
            headers=dict(response.headers),
            fetched_at=datetime.now(timezone.utc),
            error=None if response.status_code == 200 else f"http_{response.status_code}",
        )

    def _retrying_get(self, url: str) -> httpx.Response:
        @retry(stop=stop_after_attempt(self._max_retries), wait=wait_exponential(multiplier=1, max=10))
        def _get() -> httpx.Response:
            return self._client.get(url)

        return _get()

    def close(self) -> None:
        self._client.close()
