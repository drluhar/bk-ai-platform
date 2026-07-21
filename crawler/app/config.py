"""Central runtime configuration loaded from environment / .env."""
from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    database_url: str = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg://bk_app:changeme@localhost:5432/bk_ai_platform",
    )
    http_timeout_seconds: float = float(os.getenv("HTTP_TIMEOUT_SECONDS", "15"))
    http_max_retries: int = int(os.getenv("HTTP_MAX_RETRIES", "3"))
    crawl_delay_seconds: float = float(os.getenv("CRAWL_DELAY_SECONDS", "1.0"))
    user_agent: str = os.getenv(
        "USER_AGENT", "BKKnowledgePlatformBot/0.1 (+https://example.org/bot-info)"
    )
    raw_html_dir: str = os.getenv("RAW_HTML_DIR", "data/raw_html")
    cleaned_html_dir: str = os.getenv("CLEANED_HTML_DIR", "data/cleaned_html")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")


settings = Settings()
