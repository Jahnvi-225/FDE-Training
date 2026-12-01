# Day 3 - Development Log

**Date:** December 1, 2026
**Project:** FDE Training — Multi-Provider LLM & Semantic Search API
**Engineer:** Jahnvi

---

## Summary

Day 3 focused on adding **keyword search** (`GET /search`), cleaning up Swagger UI tags (`System`), and building a full **semantic search pipeline** powered by **Neon PostgreSQL (`pgvector`)** and **Google Gemini embeddings** (`gemini-embedding-001`, 768 dimensions), including database migrations, document seeding, live evaluation, and 56 passing unit tests.

---

## Work Done

### 1. Keyword Search Service & Endpoint (`GET /search`)
- **Schemas ([`src/schemas/search.py`](../../src/schemas/search.py)):** Added `DocumentItem` and `KeywordSearchResponse`.
- **Service ([`src/services/search_service.py`](../../src/services/search_service.py)):** Implemented `SearchService.search_by_keyword(keyword)` for case-insensitive substring matching across both `content` and `metadata` in [`sample_documents.py`](../../src/data/sample_documents.py).
- **Endpoint ([`src/routes/endpoints/search.py`](../../src/routes/endpoints/search.py)):** Added `GET /search?keyword=...` with validation (`400` on blank keyword, `422` on missing query param).

---

### 2. Merged `System` & `General` Tags
- Updated [`src/routes/endpoints/health.py`](../../src/routes/endpoints/health.py) to use `router = APIRouter(tags=["System"])` so both `GET /health` and `GET /` are grouped cleanly under **System** in `/docs`.

---

### 3. Neon PostgreSQL + `pgvector` + Gemini Embeddings Setup
- **Dependencies installed via `uv`:** `psycopg[binary]`, `pgvector`, `google-genai`.
- **Configuration ([`src/core/config.py`](../../src/core/config.py)):** Added `DATABASE_URL`, `GEMINI_API_KEY`, `EMBEDDING_MODEL = "gemini-embedding-001"`, and `EMBEDDING_DIMENSIONS = 768`.
- **Exceptions ([`src/core/exceptions.py`](../../src/core/exceptions.py)):** Added `DatabaseNotConfiguredException` (`503`) and `DocumentStoreException` (`502`) integrated with the global exception handlers.
- **Windows Async Fix ([`src/main.py`](../../src/main.py)):** Configured `WindowsSelectorEventLoopPolicy` on `win32` for async `psycopg` compatibility.

---

### 4. Database Migration (`migrations/001_create_documents.sql`)
Created [`migrations/001_create_documents.sql`](../../migrations/001_create_documents.sql):
- Enables `vector` extension (`CREATE EXTENSION IF NOT EXISTS vector;`)
- Creates `documents` table (`id`, `content`, `embedding VECTOR(768)`, `metadata JSONB`, `created_at`)
- Creates `HNSW` index (`vector_cosine_ops`) for fast `<=>` cosine similarity search
- Creates `GIN` index on `metadata` for fast `@>` JSONB filtering

---

### 5. Embedding & Document Services
- **[`src/services/embedding_service.py`](../../src/services/embedding_service.py):** `EmbeddingService` generates 768-dim vectors for `RETRIEVAL_DOCUMENT` and `RETRIEVAL_QUERY` using `gemini-embedding-001` with timeouts and latency logging.
- **[`src/services/document_service.py`](../../src/services/document_service.py):** `DocumentService` manages async Neon connections (`psycopg.AsyncConnection` + `register_vector_async`), `insert_document(...)`, and `semantic_search(...)` ordered by cosine distance (`<=>`) with optional `metadata_filters`.

---

### 6. Semantic Search Endpoint (`POST /search/semantic`)
- Added `SemanticSearchRequest`, `SemanticSearchResult`, and `SemanticSearchResponse` in [`src/schemas/search.py`](../../src/schemas/search.py).
- `query` is required; `limit` defaults to `5` (omitted from default `/docs` example payload); `metadata_filters` is optional (`None`).
- Added `@router.post("/search/semantic")` in [`src/routes/endpoints/search.py`](../../src/routes/endpoints/search.py).

---

### 7. Seeding & Live Evaluation (`scripts/`)
- **[`scripts/seed_documents.py`](../../scripts/seed_documents.py):** Applied migration and seeded all **30/30** `SAMPLE_DOCUMENTS` into Neon (`0 failed`).
- **[`scripts/evaluate_semantic_search.py`](../../scripts/evaluate_semantic_search.py):** Evaluated 6 natural-language queries; **6/6** matched their expected category as Rank #1 (cosine similarities `0.7175`–`0.7820`).

---

### 8. Unit Tests (`56 Passed`)
Added [`tests/test_search_service.py`](../../tests/test_search_service.py) and [`tests/test_document_service.py`](../../tests/test_document_service.py), plus endpoint tests in [`tests/test_api_endpoints.py`](../../tests/test_api_endpoints.py).

```text
============================= 56 passed in 0.33s ==============================
```

---

## Commands Reference

```powershell
# Start server
uv run uvicorn src.main:app --reload --port 8000

# Run all unit tests
uv run pytest -v

# Seed Neon DB (if needed again)
uv run python -m scripts.seed_documents

# Run semantic search evaluation
uv run python -m scripts.evaluate_semantic_search

# Test keyword search
Invoke-RestMethod -Uri "http://127.0.0.1:8000/search?keyword=fantasy"

# Test semantic search
Invoke-RestMethod -Uri "http://127.0.0.1:8000/search/semantic" -Method Post `
  -ContentType "application/json" `
  -Body '{"query": "Practical frameworks for building lasting habits and improving daily productivity."}'
```
