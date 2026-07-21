# bk-ai-platform

Brahma Kumaris AI Knowledge Platform — source-grounded, multilingual RAG
over BKDRLuhar and Babamurli content, built on PostgreSQL 15+ with pgvector.

## Repository layout

```
bk-ai-platform/
├─ db/
│  └─ bk_ai_platform_init.sql   # core schema bootstrap (11 build-now tables)
├─ crawler/                     # crawler and extraction layer (see crawler/README.md)
└─ README.md
```

## Step 1 — initialize the database

```bash
createdb bk_ai_platform
psql -d bk_ai_platform -f db/bk_ai_platform_init.sql
```

This creates the `vector` and `pgcrypto` extensions and the 11 build-now
tables: `source`, `document`, `document_section`, `paragraph`, `chunk`,
`chunk_embedding`, `topic`, `chunk_topic`, `query_log`, `answer_log`,
`answer_citation`.

Deferred to a later migration: `translation`, `feedback`, `search_profile`,
`app_user`, `chat_session`, `system_config`, `migration_log`.

## Step 2 — set up the crawler

See [`crawler/README.md`](crawler/README.md) for the ingestion pipeline
quick start (seeding sources, running a pilot crawl for BKDRLuhar and
Babamurli, and applying the optional `crawl_run` / `crawl_error` logging
tables).

## Roadmap

1. Database schema (this repo, `db/bk_ai_platform_init.sql`) — done.
2. Crawler and extraction layer (this repo, `crawler/`) — skeleton in place,
   BKDRLuhar adapter implemented, Babamurli adapter needs selector tuning.
3. Pilot crawl of 50-100 pages per site, manual quality review.
4. Embeddings backfill job (`chunk_embedding`).
5. Hybrid search / RAG API (FastAPI).
6. Admin panel, trainer kit, prompt engineering, and topic taxonomy
   enrichment.
