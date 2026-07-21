"""Re-run extraction for a single already-fetched page (debugging tool).

Useful when tuning an adapter's selectors without re-hitting the network:
    python -m app.jobs.reextract_page --source bkdrluhar.com --url https://bkdrluhar.com/some-page
"""
from __future__ import annotations

import argparse

from app.crawler.client import HttpFetcher
from app.crawler.pipeline import PageProcessor
from app.db.engine import get_session
from app.logging import configure_logging, get_logger
from app.sites.babamurli import BabamurliAdapter
from app.sites.bkdrluhar import BKDRLuharAdapter

logger = get_logger(component="reextract_page")

_ADAPTERS = {
    "bkdrluhar.com": BKDRLuharAdapter,
    "babamurli.com": BabamurliAdapter,
}


def main() -> None:
    configure_logging()
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True, choices=sorted(_ADAPTERS))
    parser.add_argument("--url", required=True)
    args = parser.parse_args()

    adapter = _ADAPTERS[args.source]()
    fetcher = HttpFetcher()
    page = fetcher.fetch(args.url)
    fetcher.close()

    if not page.ok:
        logger.error("fetch_failed", url=args.url, error=page.error)
        return

    processor = PageProcessor(adapter)
    extracted = processor.extract_page(page.html, page.final_url)
    logger.info(
        "reextracted",
        title=extracted.title,
        doc_type=extracted.doc_type,
        num_sections=len(extracted.sections),
        num_paragraphs=len(extracted.paragraphs),
    )

    with get_session() as session:
        from app.db.repos.source_repo import SourceRepository

        source = SourceRepository(session).get_by_name(adapter.source_name)
        if source is None:
            logger.warning("source_not_seeded", source_name=adapter.source_name)
            return
        processor.persist(session, source.id, extracted)


if __name__ == "__main__":
    main()
