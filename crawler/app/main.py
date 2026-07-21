"""Convenience entry point.

Prefer calling the job modules directly (they accept CLI args):
    python -m app.jobs.seed_sources
    python -m app.jobs.crawl_site --source bkdrluhar.com --seed-url https://bkdrluhar.com/ --max-pages 50

This file exists mainly so `python -m app.main --help` gives a pointer to
those entry points instead of failing with "No module named app.main".
"""
from __future__ import annotations


def main() -> None:
    print(__doc__)


if __name__ == "__main__":
    main()
