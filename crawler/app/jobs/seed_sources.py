"""Seed the `source` table with the pilot BK sites.

Run with: python -m app.jobs.seed_sources
"""
from __future__ import annotations

from app.db.engine import get_session
from app.db.repos.source_repo import SourceRepository
from app.logging import configure_logging, get_logger
from app.schemas.document import PILOT_SOURCES

logger = get_logger(component="seed_sources")


def main() -> None:
    configure_logging()
    with get_session() as session:
        repo = SourceRepository(session)
        for seed in PILOT_SOURCES:
            source = repo.upsert(seed.name, seed.base_url, seed.description)
            logger.info("source_seeded", name=source.name, id=source.id)


if __name__ == "__main__":
    main()
