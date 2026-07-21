"""Pilot crawl runner.

Example:
    python -m app.jobs.crawl_site --source bkdrluhar.com \\
        --seed-url https://bkdrluhar.com/ --max-pages 50
"""
from __future__ import annotations

import argparse

from app.crawler.pipeline import CrawlJobRunner
from app.db.engine import get_session
from app.logging import configure_logging, get_logger
from app.sites.babamurli import BabamurliAdapter
from app.sites.bkdrluhar import BKDRLuharAdapter

logger = get_logger(component="crawl_site")

_ADAPTERS = {
    "bkdrluhar.com": BKDRLuharAdapter,
    "babamurli.com": BabamurliAdapter,
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run a pilot crawl for one BK source.")
    parser.add_argument("--source", required=True, choices=sorted(_ADAPTERS))
    parser.add_argument("--seed-url", required=True, action="append", dest="seed_urls")
    parser.add_argument("--max-pages", type=int, default=50)
    parser.add_argument("--sitemap-url", default=None)
    parser.add_argument("--job-type", default="pilot")
    return parser.parse_args()


def main() -> None:
    configure_logging()
    args = parse_args()
    adapter_cls = _ADAPTERS[args.source]
    adapter = adapter_cls()
    base_url = f"https://{args.source}"

    with get_session() as session:
        runner = CrawlJobRunner(session, adapter)
        result = runner.run(
            base_url=base_url,
            seed_urls=args.seed_urls,
            max_pages=args.max_pages,
            job_type=args.job_type,
            sitemap_url=args.sitemap_url,
        )
        logger.info(
            "crawl_run_finished",
            crawl_run_id=result.crawl_run_id,
            source=result.source_name,
            fetched=result.pages_fetched,
            extracted=result.pages_extracted,
            failed=result.pages_failed,
            status=result.status,
        )


if __name__ == "__main__":
    main()
