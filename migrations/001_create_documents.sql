-- Document store for Gemini embeddings + pgvector semantic search on Neon PostgreSQL.

BEGIN;

CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS documents (
    id          BIGSERIAL PRIMARY KEY,
    content     TEXT NOT NULL,
    embedding   VECTOR(768) NOT NULL,
    metadata    JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- HNSW index for fast cosine similarity search (<=>)
CREATE INDEX IF NOT EXISTS documents_embedding_hnsw_idx
    ON documents
    USING hnsw (embedding vector_cosine_ops);

-- GIN index for fast JSONB metadata filtering (@>)
CREATE INDEX IF NOT EXISTS documents_metadata_gin_idx
    ON documents
    USING gin (metadata);

COMMIT;
