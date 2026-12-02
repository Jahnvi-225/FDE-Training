# Day 4 - Development Log

**Date:** December 2, 2026
**Project:** FDE Training — Multi-Provider LLM & Semantic Search API
**Engineer:** Jahnvi

---

## Summary

Day 4 focused on upgrading keyword search to **PostgreSQL `tsquery`** for fair whole-sentence comparison against semantic search, benchmarking both search methods across 10 queries with latency tracking, and building a **token-based PDF chunking pipeline** (`tiktoken` + `pypdf`) to evaluate `Policy/` PDFs across multiple `(chunk_size, chunk_overlap)` configurations in Neon PostgreSQL.

---

## Work Done

### 1. Upgraded Keyword Search to PostgreSQL `tsquery` (`GET /search`)
- **[`src/services/search_service.py`](../../src/services/search_service.py):** Replaced in-memory substring matching with async Neon PostgreSQL full-text search using `to_tsvector('english', ...)` and `plainto_tsquery('english', ...)` ordered by `ts_rank(...) DESC`.
- **[`src/schemas/search.py`](../../src/schemas/search.py):** Added `id` and `rank` fields to `DocumentItem`.
- **[`src/routes/endpoints/search.py`](../../src/routes/endpoints/search.py):** Added `limit` query parameter (`default=5`) to `GET /search` to match `POST /search/semantic`.

---

### 2. Keyword vs. Semantic Search Benchmark (`scripts/compare_search.py`)
- Created [`scripts/compare_search.py`](../../scripts/compare_search.py) to run 10 diverse queries sequentially against `SearchService.search_by_keyword` and `DocumentService.semantic_search`.
- Generated [`docs/search_comparison_results.md`](../search_comparison_results.md) with hit counts, top similarity/rank scores, and per-query latencies (ms):
  - **Keyword (`tsquery`):** 3/10 queries matched (`Colleen Hoover`, `Atomic Habits`, `fantasy book with magical worlds and dragons`), ~2.2s–3.5s latency.
  - **Semantic (`pgvector`):** 10/10 queries matched (30/30 hits), ~5.5s–5.8s latency.

---

### 3. Token-Based Chunking & Policy PDF Experiment
- **Dependencies installed via `uv`:** `tiktoken`, `pypdf`.
- **[`src/services/chunking_service.py`](../../src/services/chunking_service.py):** Token-based overlapping chunker (`cl100k_base`) with `EXPERIMENT_CONFIGS`:
  - `(chunk_size=300, chunk_overlap=50)`
  - `(chunk_size=500, chunk_overlap=75)`
  - `(chunk_size=800, chunk_overlap=100)`
- **[`scripts/chunking_experiment.py`](../../scripts/chunking_experiment.py):**
  - Extracts text from `Policy/` PDFs (`Appraisal.pdf`, `leave_of_absence.pdf`, `work_from_home.pdf`).
  - Truncates and re-populates `documents` in Neon for each chunking config (supports both `EXPERIMENT_CONFIGS` and `--interactive` mode).
  - Evaluates 5 policy queries on both keyword (`tsquery`) and semantic (`pgvector`) search and writes results to [`docs/chunking_experiment_results.md`](../chunking_experiment_results.md).

---

### 4. Fixed PDF `NUL (0x00)` Byte Handling
- Stripped `\x00` bytes in `load_policy_documents()` ([`scripts/chunking_experiment.py`](../../scripts/chunking_experiment.py)) and `DocumentService.insert_document()` ([`src/services/document_service.py`](../../src/services/document_service.py)) to prevent `psycopg.DataError: PostgreSQL text fields cannot contain NUL (0x00) bytes`.

---

### 5. Unit Tests (`59 Passed`)
- Added [`tests/test_chunking_service.py`](../../tests/test_chunking_service.py) and updated [`tests/test_search_service.py`](../../tests/test_search_service.py) and [`tests/test_api_endpoints.py`](../../tests/test_api_endpoints.py).

```text
============================= 59 passed in 0.96s ==============================
```

---

## Commands Reference

```powershell
# Run all unit tests
uv run pytest -v

# Run keyword vs semantic comparison (10 queries)
uv run python -m scripts.compare_search

# Run Policy PDF chunking experiments (all 3 configs)
uv run python -m scripts.chunking_experiment

# Run Policy PDF chunking experiment interactively
uv run python -m scripts.chunking_experiment --interactive
```
