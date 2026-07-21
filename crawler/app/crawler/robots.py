"""RobotsPolicy: checks allowed paths and crawl delay via robots.txt."""
from __future__ import annotations

from urllib.robotparser import RobotFileParser

from app.logging import get_logger

logger = get_logger(component="RobotsPolicy")


class RobotsPolicy:
    def __init__(self, base_url: str, user_agent: str = "*") -> None:
        self.base_url = base_url.rstrip("/")
        self.user_agent = user_agent
        self._parser = RobotFileParser()
        self._loaded = False

    def load(self) -> None:
        try:
            self._parser.set_url(f"{self.base_url}/robots.txt")
            self._parser.read()
            self._loaded = True
        except Exception as exc:  # robots.txt missing/unreachable -> allow by default
            logger.warning("robots_load_failed", base_url=self.base_url, error=str(exc))
            self._loaded = False

    def is_allowed(self, url: str) -> bool:
        if not self._loaded:
            return True
        return self._parser.can_fetch(self.user_agent, url)

    def crawl_delay(self) -> float | None:
        if not self._loaded:
            return None
        return self._parser.crawl_delay(self.user_agent)
