-- Optional operational tables for crawl observability.
-- Apply AFTER db/bk_ai_platform_init.sql has been run.
--
-- These sit outside the 11-table "build now" RAG core because they are
-- infrastructure/observability tables, not retrieval tables — but a
-- crawler needs them from day one to answer "which URLs failed?",
-- "was it fetch or extraction?", and "how many usable pages did this run
-- produce?" during pilot onboarding of a new site.
--
-- Run with:
--   psql -d bk_ai_platform -f sql/crawl_logging_tables.sql

BEGIN;

CREATE TABLE IF NOT EXISTS crawl_run (
    id                  BIGSERIAL PRIMARY KEY,
    source_id           BIGINT NOT NULL REFERENCES source(id) ON DELETE CASCADE,
    job_type            TEXT NOT NULL,         -- full, incremental, pilot
    status              TEXT NOT NULL,         -- queued, running, completed, failed, partial
    started_at          TIMESTAMPTZ NOT NULL DEFAULT now(),
    finished_at         TIMESTAMPTZ,
    max_pages           INTEGER,
    pages_discovered    INTEGER NOT NULL DEFAULT 0,
    pages_fetched       INTEGER NOT NULL DEFAULT 0,
    pages_extracted     INTEGER NOT NULL DEFAULT 0,
    pages_failed        INTEGER NOT NULL DEFAULT 0,
    notes               TEXT,
    meta                JSONB NOT NULL DEFAULT '{}'::jsonb
);

CREATE INDEX IF NOT EXISTS idx_crawl_run_source_id ON crawl_run(source_id);
CREATE INDEX IF NOT EXISTS idx_crawl_run_status ON crawl_run(status);

CREATE TABLE IF NOT EXISTS crawl_error (
    id                  BIGSERIAL PRIMARY KEY,
    crawl_run_id        BIGINT NOT NULL REFERENCES crawl_run(id) ON DELETE CASCADE,
    source_id           BIGINT NOT NULL REFERENCES source(id) ON DELETE CASCADE,
    url                 TEXT NOT NULL,
    stage               TEXT NOT NULL,         -- discover, fetch, parse, extract, persist, chunk
    error_type          TEXT NOT NULL,
    message             TEXT,
    status_code         INTEGER,
    traceback_text      TEXT,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now(),
    meta                JSONB NOT NULL DEFAULT '{}'::jsonb
);

CREATE INDEX IF NOT EXISTS idx_crawl_error_crawl_run_id ON crawl_error(crawl_run_id);
CREATE INDEX IF NOT EXISTS idx_crawl_error_source_id ON crawl_error(source_id);
CREATE INDEX IF NOT EXISTS idx_crawl_error_stage ON crawl_error(stage);

COMMIT;
