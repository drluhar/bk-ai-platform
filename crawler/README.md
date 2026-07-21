# BK Crawler Skeleton

Python 3.11+ project skeleton for crawling static HTML sites like BKDRLuhar
and Babamurli, extracting structured content, and inserting into the
PostgreSQL schema:
- source
- document
- document_section
- paragraph
- chunk

Also includes operational logging tables:
- crawl_run
- crawl_error

## Quick start

1. Create a virtualenv and install dependencies:
   ```
   python3 -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Copy `.env.example` to `.env` and set `DATABASE_URL` (and other settings).
3. Ensure the core schema SQL has already been applied:
   ```
   psql -d bk_ai_platform -f ../db/bk_ai_platform_init.sql
   ```
4. Apply the optional crawl logging SQL:
   ```
   psql -d bk_ai_platform -f sql/crawl_logging_tables.sql
   ```
5. Seed sources (babamurli.com, bkdrluhar.com):
   ```
   python -m app.jobs.seed_sources
   ```
6. Run a pilot crawl:
   ```
   python -m app.jobs.crawl_site --source bkdrluhar.com --max-pages 50 --seed-url https://bkdrluhar.com/
   ```
7. Run tests:
   ```
   pip install pytest
   pytest
   ```

## Folder structure

```
crawler/
├─ app/
│  ├─ main.py
│  ├─ config.py
│  ├─ logging.py
│  ├─ db/
│  │  ├─ engine.py
│  │  ├─ models.py
│  │  └─ repos/
│  │     ├─ source_repo.py
│  │     ├─ document_repo.py
│  │     ├─ section_repo.py
│  │     ├─ paragraph_repo.py
│  │     ├─ chunk_repo.py
│  │     └─ crawl_repo.py
│  ├─ crawler/
│  │  ├─ client.py          # HttpFetcher
│  │  ├─ robots.py          # RobotsPolicy
│  │  ├─ frontier.py        # UrlFrontier
│  │  ├─ url_filters.py
│  │  ├─ sitemap.py         # SitemapLoader
│  │  └─ pipeline.py        # PageProcessor, CrawlJobRunner
│  ├─ extract/
│  │  ├─ html_cleaner.py
│  │  ├─ metadata.py
│  │  ├─ structure.py
│  │  ├─ paragraphs.py
│  │  ├─ chunking.py
│  │  └─ fingerprints.py
│  ├─ sites/
│  │  ├─ base.py            # SiteAdapter protocol
│  │  ├─ bkdrluhar.py
│  │  └─ babamurli.py
│  ├─ jobs/
│  │  ├─ seed_sources.py
│  │  ├─ crawl_site.py
│  │  ├─ reextract_page.py
│  │  └─ chunk_documents.py
│  ├─ schemas/
│  │  ├─ crawl.py
│  │  ├─ extracted.py
│  │  └─ document.py
│  └─ utils/
│     ├─ text.py
│     ├─ urls.py
│     ├─ dates.py
│     └─ hashing.py
├─ tests/
│  ├─ test_bkdrluhar_extract.py
│  ├─ test_babamurli_extract.py
│  └─ test_chunking.py
├─ scripts/
│  ├─ seed_sources.py
│  └─ pilot_urls.py
├─ data/
│  ├─ raw_html/
│  ├─ cleaned_html/
│  └─ samples/
├─ sql/
│  └─ crawl_logging_tables.sql
├─ .env.example
├─ pyproject.toml
└─ requirements.txt
```

## Notes

- Designed for static HTML sites.
- Embeddings are intentionally excluded from this skeleton's runtime path;
  run them as a later batch job against `chunk_embedding` (not yet
  implemented — see `app/jobs/` for where to add `embed_chunks.py`).
- Uses SQLAlchemy Core/ORM style with explicit repository methods and
  idempotent upserts (re-running a crawl for the same document replaces its
  sections/paragraphs/chunks rather than duplicating them).
- `BKDRLuharAdapter` implements real title/section/paragraph/Murli-date
  extraction; `BabamurliAdapter` is a starting point with TODOs — validate
  both against live pages before scaling past the pilot (50-100 pages).
- Before a full crawl, review: title accuracy, Murli date extraction,
  paragraph cleanliness, chunk boundaries, and duplicate detection.
