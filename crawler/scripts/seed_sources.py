"""Thin wrapper so the seeding job can also be run as a plain script:
    python scripts/seed_sources.py
(equivalent to `python -m app.jobs.seed_sources`)
"""
from app.jobs.seed_sources import main

if __name__ == "__main__":
    main()
