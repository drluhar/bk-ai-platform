-- bk_ai_platform_init.sql
-- Brahma Kumaris AI Knowledge Platform — core schema bootstrap
-- PostgreSQL 15+ (uses gen_random_uuid() from pgcrypto and vector type from pgvector)
--
-- Scope: the 11 "build-now" tables that support ingestion, structure
-- preservation, chunking, embedding search, topic mapping, answer
-- generation logging, and source citation tracing for a first BK
-- knowledge assistant:
--   source, document, document_section, paragraph, chunk, chunk_embedding,
--   topic, chunk_topic, query_log, answer_log, answer_citation
--
-- Deferred to a later migration (outside this file's scope):
--   translation, feedback, search_profile, app_user, chat_session,
--   system_config, migration_log
--
-- Run with:
--   psql -d bk_ai_platform -f bk_ai_platform_init.sql

BEGIN;

-- ============================================================
-- Extensions
-- ============================================================
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- ============================================================
-- source
-- Purpose: authoritative registry of upstream content providers
-- (e.g. babamurli.com, bkdrluhar.com).
-- ============================================================
CREATE TABLE source (
    id              BIGSERIAL PRIMARY KEY,
    name            TEXT NOT NULL UNIQUE,
    base_url        TEXT,
    description     TEXT,
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE UNIQUE INDEX idx_source_name_unique ON source(name);

-- ============================================================
-- document
-- Purpose: top-level record for each ingested content item
-- (Murli, article, transcript, book entry).
-- ============================================================
CREATE TABLE document (
    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_id               BIGINT NOT NULL REFERENCES source(id) ON DELETE RESTRICT,
    external_id             TEXT,
    canonical_url           TEXT,
    doc_type                TEXT NOT NULL,
    title                   TEXT,
    language_code           VARCHAR(10) NOT NULL,
    original_language_code  VARCHAR(10),
    murli_type              TEXT,
    murli_date              DATE,
    author_name             TEXT,
    tags                    TEXT[] NOT NULL DEFAULT '{}',
    summary                 TEXT,
    published_at            TIMESTAMPTZ,
    scraped_at              TIMESTAMPTZ NOT NULL DEFAULT now(),
    content_hash            TEXT,
    version_no              INTEGER NOT NULL DEFAULT 1,
    is_active               BOOLEAN NOT NULL DEFAULT TRUE,
    metadata                JSONB NOT NULL DEFAULT '{}'::jsonb,
    CONSTRAINT uq_document_source_external UNIQUE (source_id, external_id)
);

CREATE INDEX idx_document_source_id ON document(source_id);
CREATE INDEX idx_document_doc_type ON document(doc_type);
CREATE INDEX idx_document_language_code ON document(language_code);
CREATE INDEX idx_document_murli_date ON document(murli_date);
CREATE INDEX idx_document_published_at ON document(published_at);
CREATE INDEX idx_document_tags_gin ON document USING GIN(tags);
CREATE INDEX idx_document_metadata_gin ON document USING GIN(metadata);

-- ============================================================
-- document_section
-- Purpose: stores section boundaries and headings inside a document.
-- ============================================================
CREATE TABLE document_section (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id     UUID NOT NULL REFERENCES document(id) ON DELETE CASCADE,
    section_index   INTEGER NOT NULL,
    heading         TEXT,
    heading_level   SMALLINT,
    start_char      INTEGER,
    end_char        INTEGER,
    metadata        JSONB NOT NULL DEFAULT '{}'::jsonb,
    CONSTRAINT uq_document_section UNIQUE (document_id, section_index)
);

CREATE INDEX idx_document_section_document_id ON document_section(document_id);

-- ============================================================
-- paragraph
-- Purpose: stores paragraph-level source text for traceability and
-- chunk creation.
-- ============================================================
CREATE TABLE paragraph (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id     UUID NOT NULL REFERENCES document(id) ON DELETE CASCADE,
    section_id      UUID REFERENCES document_section(id) ON DELETE SET NULL,
    para_index      INTEGER NOT NULL,
    text            TEXT NOT NULL,
    language_code   VARCHAR(10) NOT NULL,
    char_start      INTEGER,
    char_end        INTEGER,
    metadata        JSONB NOT NULL DEFAULT '{}'::jsonb,
    CONSTRAINT uq_paragraph_doc_index UNIQUE (document_id, para_index)
);

CREATE INDEX idx_paragraph_document_id ON paragraph(document_id);
CREATE INDEX idx_paragraph_section_id ON paragraph(section_id);
CREATE INDEX idx_paragraph_text_fts
    ON paragraph
    USING GIN (to_tsvector('simple', coalesce(text, '')));

-- ============================================================
-- chunk
-- Purpose: stores retrieval-ready text units used by the RAG retriever.
-- ============================================================
CREATE TABLE chunk (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id     UUID NOT NULL REFERENCES document(id) ON DELETE CASCADE,
    paragraph_id    UUID REFERENCES paragraph(id) ON DELETE SET NULL,
    chunk_index     INTEGER NOT NULL,
    text            TEXT NOT NULL,
    language_code   VARCHAR(10) NOT NULL,
    tokens_count    INTEGER,
    char_start      INTEGER,
    char_end        INTEGER,
    chunk_hash      TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    metadata        JSONB NOT NULL DEFAULT '{}'::jsonb,
    CONSTRAINT uq_chunk_doc_index UNIQUE (document_id, chunk_index)
);

CREATE INDEX idx_chunk_document_id ON chunk(document_id);
CREATE INDEX idx_chunk_paragraph_id ON chunk(paragraph_id);
CREATE INDEX idx_chunk_language_code ON chunk(language_code);
CREATE INDEX idx_chunk_text_fts
    ON chunk
    USING GIN (to_tsvector('simple', coalesce(text, '')));
CREATE INDEX idx_chunk_metadata_gin ON chunk USING GIN(metadata);

-- ============================================================
-- chunk_embedding
-- Purpose: stores pgvector embeddings for chunks for semantic retrieval.
-- Only this table uses pgvector in the build-now scope.
-- ============================================================
CREATE TABLE chunk_embedding (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    chunk_id        UUID NOT NULL REFERENCES chunk(id) ON DELETE CASCADE,
    model_name      TEXT NOT NULL,
    embedding       vector(1536) NOT NULL,
    embedding_dim   INTEGER NOT NULL DEFAULT 1536,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_chunk_embedding UNIQUE (chunk_id, model_name)
);

CREATE INDEX idx_chunk_embedding_chunk_id ON chunk_embedding(chunk_id);
CREATE INDEX idx_chunk_embedding_model_name ON chunk_embedding(model_name);
-- ivfflat requires rows + ANALYZE to be effective; created up front so the
-- pipeline doesn't need a follow-up DDL migration once data lands.
CREATE INDEX idx_chunk_embedding_vector_cosine
    ON chunk_embedding
    USING ivfflat (embedding vector_cosine_ops)
    WITH (lists = 100);

-- ============================================================
-- topic
-- Purpose: stores the controlled BK topic taxonomy (Rajyoga, Atma,
-- Paramatma, virtues, Murli themes, meditation, etc.)
-- ============================================================
CREATE TABLE topic (
    id              BIGSERIAL PRIMARY KEY,
    code            TEXT NOT NULL UNIQUE,
    name            TEXT NOT NULL,
    description     TEXT,
    parent_topic_id BIGINT REFERENCES topic(id) ON DELETE SET NULL,
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    metadata        JSONB NOT NULL DEFAULT '{}'::jsonb
);

CREATE UNIQUE INDEX idx_topic_code_unique ON topic(code);
CREATE INDEX idx_topic_parent_topic_id ON topic(parent_topic_id);

-- ============================================================
-- chunk_topic
-- Purpose: links chunks to spiritual topics with optional relevance score.
-- ============================================================
CREATE TABLE chunk_topic (
    chunk_id        UUID NOT NULL REFERENCES chunk(id) ON DELETE CASCADE,
    topic_id        BIGINT NOT NULL REFERENCES topic(id) ON DELETE CASCADE,
    relevance_score NUMERIC(5,4),
    assigned_by     TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (chunk_id, topic_id)
);

CREATE INDEX idx_chunk_topic_topic_id ON chunk_topic(topic_id);

-- ============================================================
-- query_log
-- Purpose: stores each incoming user question for retrieval, analytics,
-- and audit.
--
-- Design note: session_id / user_id are reserved integration columns.
-- They are intentionally NOT foreign keys yet because chat_session and
-- app_user are outside this migration's 11-table scope. Add the FKs in
-- a later migration once those tables are introduced.
-- ============================================================
CREATE TABLE query_log (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id      UUID,
    user_id         UUID,
    query_text      TEXT NOT NULL,
    language_code   VARCHAR(10) NOT NULL,
    intent_label    TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    meta            JSONB NOT NULL DEFAULT '{}'::jsonb
);

CREATE INDEX idx_query_log_session_id ON query_log(session_id);
CREATE INDEX idx_query_log_user_id ON query_log(user_id);
CREATE INDEX idx_query_log_created_at ON query_log(created_at);

-- ============================================================
-- answer_log
-- Purpose: stores the generated answer for each query with runtime
-- metadata (model, latency, token counts).
-- ============================================================
CREATE TABLE answer_log (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    query_id            UUID NOT NULL REFERENCES query_log(id) ON DELETE CASCADE,
    model_name          TEXT NOT NULL,
    answer_text         TEXT NOT NULL,
    latency_ms          INTEGER,
    prompt_tokens       INTEGER,
    completion_tokens   INTEGER,
    total_tokens        INTEGER,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now(),
    meta                JSONB NOT NULL DEFAULT '{}'::jsonb
);

CREATE INDEX idx_answer_log_query_id ON answer_log(query_id);
CREATE INDEX idx_answer_log_created_at ON answer_log(created_at);

-- ============================================================
-- answer_citation
-- Purpose: stores the chunk/document evidence used to support each
-- generated answer — the grounding trail for the RAG pipeline.
-- ============================================================
CREATE TABLE answer_citation (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    answer_id       UUID NOT NULL REFERENCES answer_log(id) ON DELETE CASCADE,
    chunk_id        UUID REFERENCES chunk(id) ON DELETE SET NULL,
    document_id     UUID REFERENCES document(id) ON DELETE SET NULL,
    score           NUMERIC(7,6),
    citation_order  INTEGER NOT NULL,
    snippet         TEXT,
    CONSTRAINT uq_answer_citation_order UNIQUE (answer_id, citation_order)
);

CREATE INDEX idx_answer_citation_answer_id ON answer_citation(answer_id);
CREATE INDEX idx_answer_citation_chunk_id ON answer_citation(chunk_id);
CREATE INDEX idx_answer_citation_document_id ON answer_citation(document_id);

COMMIT;
