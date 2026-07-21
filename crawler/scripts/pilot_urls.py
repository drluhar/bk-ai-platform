"""Pilot URL list for the 50-100 page trial crawl.

Fill these in with real URLs before running the pilot:
- 25-40 Murli pages
- 15-30 article/teaching pages
- 10-20 mixed pages covering each site structure variant

Then run, e.g.:
    python -m app.jobs.crawl_site --source bkdrluhar.com --max-pages 80 \\
        --seed-url https://bkdrluhar.com/
"""

BKDRLUHAR_PILOT_URLS: list[str] = [
    "https://bkdrluhar.com/",
    # TODO: add 25-40 murli URLs, 15-30 article URLs, 10-20 mixed URLs
]

BABAMURLI_PILOT_URLS: list[str] = [
    "https://babamurli.com/",
    # TODO: add 25-40 murli URLs, 15-30 article URLs, 10-20 mixed URLs
]
