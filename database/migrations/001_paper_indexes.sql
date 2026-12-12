
-- ResearchOS v0.8
-- Migration 001: Persistent Vector Index Management

BEGIN;

CREATE TABLE IF NOT EXISTS paper_indexes (

    id BIGINT GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    paper_id BIGINT NOT NULL
        REFERENCES papers(id) ON DELETE CASCADE,

    document_hash TEXT NOT NULL,

    collection_name TEXT NOT NULL,

    embedding_model TEXT NOT NULL,

    chunk_size INTEGER NOT NULL
        CHECK (chunk_size > 0),

    chunk_overlap INTEGER NOT NULL
        CHECK (
            chunk_overlap >= 0
            AND chunk_overlap < chunk_size
        ),

    pipeline_version TEXT NOT NULL DEFAULT '1',

    total_chunks INTEGER NOT NULL
        CHECK (total_chunks > 0),

    total_pages INTEGER NOT NULL
        CHECK (total_pages > 0),

    indexed_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT unique_paper_index
        UNIQUE (
            paper_id,
            document_hash,
            embedding_model,
            chunk_size,
            chunk_overlap,
            pipeline_version
        ),

    CONSTRAINT valid_document_hash
        CHECK (
            document_hash ~ '^[a-f0-9]{64}$'
        )
);

CREATE INDEX IF NOT EXISTS idx_paper_indexes_paper
    ON paper_indexes(paper_id);

CREATE INDEX IF NOT EXISTS idx_paper_indexes_hash
    ON paper_indexes(document_hash);

COMMIT;
