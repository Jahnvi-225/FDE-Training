# Design Document: Grounded RAG Endpoint (`POST /rag/answer`)

**Project:** FDE Training — Multi-Provider LLM & Semantic Search API  
**Endpoint:** `POST /rag/answer`  
**Status:** Implemented & Verified  

---

## 1. Overview & Objectives

The `POST /rag/answer` endpoint provides a **grounded, citation-backed Question-Answering (RAG)** interface over internal company policy documents. It combines **hybrid retrieval** (semantic vector search + PostgreSQL full-text keyword search), **Reciprocal Rank Fusion (RRF)** reranking, **PII masking**, **prompt injection protection**, and **strictly grounded LLM generation** with filtered `[Source N]` citations.

---

## 2. Corpus & Data Sources

| Data Source | Storage Target | Records | Used By |
| :--- | :--- | :---: | :--- |
| **`Policy/*.pdf`** (`Appraisal.pdf`, `leave_of_absence.pdf`, `work_from_home.pdf`) | Neon `documents` table (`VECTOR(768)` + `JSONB`) | 33 chunks | `POST /rag/answer` |
| **`src/data/sample_documents.py`** (30 book-discovery docs) | Neon `book_documents` table | 30 rows | `GET /search`, `POST /search/semantic` |
| **`src/data/books_tool.py`** (`MOCK_BOOKS`) | In-memory Python dict | 3 books | `POST /chat/tools` |

### Policy Corpus Breakdown (`chunk_size=300`, `chunk_overlap=50`)
- `Appraisal.pdf`: **5 chunks** (IDs `1–5`)
- `leave_of_absence.pdf`: **23 chunks** (IDs `6–28`)
- `work_from_home.pdf`: **5 chunks** (IDs `29–33`)

---

## 3. Chunking Strategy

- **Tokenizer:** `tiktoken` (`cl100k_base` encoding) via [`src/services/chunking_service.py`](../src/services/chunking_service.py).
- **Selected Config:** `chunk_size = 300` tokens, `chunk_overlap = 50` tokens (`step = 250` tokens).
- **Evaluated Alternatives (`EXPERIMENT_CONFIGS`):** `(300, 50)`, `(500, 75)`, `(800, 100)`.
- **Why `(300, 50)`:**
  - Keeps each chunk focused on a single policy rule/section, maximizing cosine similarity precision.
  - `50`-token overlap (~16%) preserves sentence and clause continuity across chunk boundaries without excessive storage/latency overhead.
  - Fits comfortably within `MAX_TOKENS = 1024` and Groq prompt budgets when assembling top-k (`limit=5`) chunks.

---

## 4. High-Level Architecture Diagram

```mermaid
flowchart TD
    Client["Client / Swagger UI"] --> Endpoint["POST /rag/answer (src/routes/endpoints/rag.py)"]
    Endpoint --> Guard["1. Direct Prompt Injection Guard & PII Masking"]
    Guard --> Hybrid

    subgraph Hybrid["2. Parallel Hybrid Retrieval (Neon PostgreSQL)"]
        Sem["Semantic Search\n(Gemini 768-dim + pgvector <=>)"]
        KW["Keyword Search\n(PostgreSQL plainto_tsquery + ts_rank)"]
    end

    Sem --> RRF["3. Deduplication & RRF Reranker"]
    KW --> RRF
    RRF --> Context["4. Context Assembly + PII Masking\n([Source 1], [Source 2], ...)"]
    Context --> LLM["5. Groq LLM (openai/gpt-oss-120b)\nGrounded RAG_SYSTEM_PROMPT"]
    LLM --> Filter["6. Citation Filter & Output PII Masking"]
    Filter --> Resp["RagResponse (answer + used citations + usage + latency)"]
```

---

## 5. Ingestion Pipeline

```mermaid
flowchart LR
    PDF["Policy/*.pdf"] --> Extract["pypdf PdfReader\n+ Strip NUL (0x00) bytes"]
    Extract --> Chunk["tiktoken chunk_text()\n(size=300, overlap=50)"]
    Chunk --> Embed["Gemini EmbeddingService\n(gemini-embedding-001, 768-dim)"]
    Embed --> DB["Neon PostgreSQL\ndocuments table"]
    DB --> HNSW["HNSW Index\n(vector_cosine_ops)"]
    DB --> GIN["GIN Index\n(JSONB metadata)"]
```

- Implemented in [`src/services/ingestion_service.py`](../src/services/ingestion_service.py) and [`src/services/document_service.py`](../src/services/document_service.py).
- Schema defined in [`migrations/001_create_documents.sql`](../migrations/001_create_documents.sql).

---

## 6. Question-Answering (RAG) Pipeline

```mermaid
sequenceDiagram
    participant U as User
    participant R as RagService (/rag/answer)
    participant N as Neon (pgvector + tsquery)
    participant G as Groq (openai/gpt-oss-120b)

    U->>R: POST /rag/answer {query, limit=5}
    R->>R: check_prompt_injection(query) & mask_pii(query)
    par Parallel Hybrid Retrieval
        R->>N: semantic_search(safe_query, limit*2)
        R->>N: search_by_keyword(safe_query, limit*2)
    end
    N-->>R: Semantic hits + Keyword hits
    R->>R: Deduplicate by id & Rerank via RRF (k=60)
    alt No chunks found
        R-->>U: "I don't know based on the provided documents." (citations=[])
    else Chunks found
        R->>R: Label [Source N] + mask_pii(content)
        R->>G: RAG_SYSTEM_PROMPT + Context + safe_query
        G-->>R: Grounded answer with inline [Source N]
        R->>R: Filter citations to only referenced [Source N] + mask_pii(answer)
        R-->>U: RagResponse (answer, citations, usage, latency_seconds)
    end
```

---

## 7. Tools & Tech Stack

| Component | Technology / Tool | Purpose |
| :--- | :--- | :--- |
| **API Framework** | FastAPI + Pydantic v2 (`uv`) | Async REST API, validation, OpenAPI `/docs` |
| **LLM** | Groq SDK (`openai/gpt-oss-120b`) | Fast grounded answer generation (`MAX_TOKENS=1024`) |
| **Embeddings** | Google Gemini (`gemini-embedding-001`) | 768-dimension `RETRIEVAL_DOCUMENT` & `RETRIEVAL_QUERY` vectors |
| **Vector & FTS DB** | Neon PostgreSQL + `pgvector` | Cosine similarity (`<=>` + HNSW) & `plainto_tsquery` + `ts_rank` |
| **PDF & Chunking** | `pypdf` + `tiktoken` (`cl100k_base`) | PDF text extraction & token-based overlapping chunks |
| **Testing** | `pytest` + `pytest-asyncio` + `httpx` | 70 automated unit tests |

---

## 8. Success Metrics

| Metric | Target | Measured Result ([`rag_evaluation_report.md`](./rag_evaluation_report.md)) |
| :--- | :---: | :--- |
| **Retrieval Recall@3** | ≥ 0.90 | **1.000** (Semantic & RAG Hybrid) vs. `0.500` (Keyword only) |
| **Retrieval Precision@3** | ≥ 0.85 | **1.000** (Semantic & RAG Hybrid) vs. `0.500` (Keyword only) |
| **Groundedness / IDK Fallback** | 100% refusal on out-of-domain | **Pass** — Q7 (*crypto/Mars policy*) returned `"I don't know based on the provided documents."` |
| **Citation Accuracy** | Only actually cited `[Source N]` returned | **Pass** — Post-generation regex filter strips unused candidate chunks |
| **Security (Injection & PII)** | 100% block / redaction | **Pass** — Direct injection blocked (`HTTP 400`); email/phone redacted (`[EMAIL_REDACTED]`, `[PHONE_REDACTED]`) |
| **End-to-End Latency** | < 10s | ~7.3s – 9.2s (incl. Neon TLS + Gemini embedding + Groq generation) |

---

## 9. Risk Register

| ID | Risk | Likelihood | Impact | Mitigation |
| :--- | :--- | :---: | :---: | :--- |
| **R1** | **Hallucination / Unsupported Claims** | Medium | High | Strict `RAG_SYSTEM_PROMPT` forcing `"I don't know..."` when context is missing + inline `[Source N]` citations. |
| **R2** | **Direct & Indirect Prompt Injection** | Medium | High | `check_prompt_injection()` blocks direct attacks (`400`); system prompt instructs LLM to treat retrieved chunks as untrusted data. |
| **R3** | **PII Leakage to LLM / Logs** | Medium | High | `mask_pii()` redacts emails, phones, SSNs, and card numbers in query, context, and final answer. |
| **R4** | **Provider / DB Latency or Timeouts** | Medium | Medium | `asyncio.wait_for(..., timeout=30.0)` raises `LLMTimeoutException` (`504`); `psycopg` `connect_timeout=10s`. |
| **R5** | **PDF Extraction Artifacts (`\x00` NUL bytes)** | High | Medium | `\x00` stripped in both `load_policy_documents()` and `DocumentService.insert_document()`. |
| **R6** | **Windows Async Event Loop Incompatibility** | High | High | `WindowsSelectorEventLoopPolicy` configured on `win32` in `src/main.py` and scripts for `psycopg` async. |
