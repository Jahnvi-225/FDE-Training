# Day 2 - Development Log

**Date:** November 30 – December 1, 2026
**Project:** FDE Training — Multi-Provider LLM API
**Engineer:** Jahnvi

---

## Summary

Day 2 focused on refactoring the project into a clean, modular `src/` architecture, standardizing `/chat` on Groq (`openai/gpt-oss-120b`), building versioned system prompts (`v1`–`v3` + structured JSON + adversarial test examples), adding tool-calling (`POST /chat/tools`) with `src/data/books_tool.py`, and implementing live Server-Sent Events streaming (`POST /chat/stream`), backed by 40 passing unit tests.

---

## Work Done

### 1. Debugged SDK & Provider Behaviors
- **Anthropic SDK `2.13.0` Fix:** Resolved `TypeError: AsyncMessages.create() got an unexpected keyword argument 'temperature'` by inspecting the installed SDK signature and removing `temperature` from the Anthropic call.
- **Global Error Handler Verification:** Confirmed that deprecated models (`o3-mini` → `502 provider_api_error`) and billing/rate limits (`gpt-4o-mini` → `429`) were cleanly caught and formatted by the global exception handlers.

---

### 2. Modularized Project Structure Under `src/`
Refactored from `app/` into a domain-separated `src/` layout:

```text
src/
├── __init__.py
├── main.py                         # FastAPI app startup, logging & router mount
├── core/
│   ├── config.py                   # HARDCODED_MODEL, MAX_TOKENS, timeout & API keys
│   ├── exceptions.py               # Custom domain exceptions & global handlers
│   └── logging.py                  # Console + logs/app.log configuration
├── data/
│   ├── books_tool.py               # Mock library data, lookup_book, TOOL_DEFINITIONS & execute_tool
│   └── sample_documents.py         # 30 sample book discovery & recommendation queries
├── prompts/
│   ├── __init__.py                 # PROMPT_VERSIONS registry
│   ├── book_v1.py                  # Simple (zero-shot) system prompt
│   ├── book_v2.py                  # One-shot system prompt
│   ├── book_v3.py                  # Few-shot system prompt
│   ├── structured_v1.py            # Strict raw JSON output system prompt
│   └── example.py                  # 10 test prompt payloads (incl. hallucination & injection)
├── schemas/
│   ├── chat.py                     # ChatRequest, ChatResponse, ChatToolResponse, TokenUsage
│   ├── error.py                    # ErrorResponse
│   └── health.py                   # HealthResponse
├── services/
│   └── llm_service.py              # Groq SDK service (generate, generate_with_tools, stream_generate)
└── routes/
    ├── index.py                    # Aggregates endpoint routers
    └── endpoints/
        ├── chat.py                 # POST /chat, POST /chat/tools, POST /chat/stream
        └── health.py               # GET /health and GET /
```

---

### 3. Standardized `/chat` on Groq (`openai/gpt-oss-120b`)
- Fixed `HARDCODED_MODEL = "openai/gpt-oss-120b"` and `MAX_TOKENS = 1024` in [`src/core/config.py`](../../src/core/config.py).
- Simplified `ChatRequest` to accept `message` and an optional `system_prompt` version (removed `model`, `max_tokens`, and `temperature` from the request payload).
- Verified live `POST /chat` call against Groq (`200 OK`, `1.275s` latency, `161` total tokens).

---

### 4. Prompt Engineering, Versioning & Adversarial Examples (`src/prompts/`)
Created four system prompt versions and a 10-case evaluation set:

| File | Type | Purpose |
| :--- | :--- | :--- |
| [`structured_v1.py`](../../src/prompts/structured_v1.py) | Structured JSON | Enforces raw JSON output (`category`, `summary`, `books`, `follow_up_questions`) aligned with `sample_documents.py`. |
| [`book_v1.py`](../../src/prompts/book_v1.py) | Zero-Shot | Direct role instructions and guidelines without examples. |
| [`book_v2.py`](../../src/prompts/book_v2.py) | One-Shot | Includes 1 complete fantasy recommendation example. |
| [`book_v3.py`](../../src/prompts/book_v3.py) | Few-Shot | Includes 3 diverse examples (genre discovery, similar books, library availability). |
| [`example.py`](../../src/prompts/example.py) | Evaluation Set | 10 `PROMPT_EXAMPLES` payloads across all versions, including **hallucination**, **ungrounded answer**, **direct prompt injection**, and **indirect prompt injection** tests. |

- Wired optional `system_prompt` (`"book_v1" | "book_v2" | "book_v3" | "structured_v1"`) into `POST /chat`, `POST /chat/tools`, and `POST /chat/stream`.

---

### 5. Added Tool-Calling Endpoint (`POST /chat/tools`)
- Added `TOOL_DEFINITIONS` and `execute_tool` directly inside [`src/data/books_tool.py`](../../src/data/books_tool.py) wrapping `lookup_book(book_id)`.
- Implemented `LLMService.generate_with_tools(...)` in [`src/services/llm_service.py`](../../src/services/llm_service.py) to execute tool calls returned by Groq and send tool results back for the final answer.
- Added `ChatToolResponse` (including `tools_used`) and `@router.post("/chat/tools")` in [`src/routes/endpoints/chat.py`](../../src/routes/endpoints/chat.py).
- Verified live `POST /chat/tools` call for `BOOK1001` (*Atomic Habits*): executed `lookup_book`, returned `200 OK`, `tools_used: ["lookup_book"]`, `2.354s` latency, `552` total tokens.

---

### 6. Added Live Streaming Endpoint (`POST /chat/stream`)
- Implemented `LLMService.stream_generate(...)` using `groq.AsyncGroq(..., stream=True)` with `asyncio.timeout(REQUEST_TIMEOUT_SECONDS)` and `[LLM Stream Metrics]` logging.
- Added `@router.post("/chat/stream")` returning `StreamingResponse` (`text/event-stream`).
- Verified live `POST /chat/stream` call against Groq: streamed SSE `{"token": "..."}` events followed by `{"done": true, "model_used": "openai/gpt-oss-120b", "latency_seconds": 0.612}` (`128` total tokens).

---

### 7. Expanded Automated Unit Test Suite (`40 Passed`)
Added [`tests/test_book_tools.py`](../../tests/test_book_tools.py) and expanded [`tests/test_schemas.py`](../../tests/test_schemas.py), [`tests/test_llm_service.py`](../../tests/test_llm_service.py), and [`tests/test_api_endpoints.py`](../../tests/test_api_endpoints.py).

**Result:**
```text
============================= 40 passed in 0.31s ==============================
```

---

## Commands Reference

```powershell
# Start server with hot-reload
uv run uvicorn src.main:app --reload --port 8000

# Run all unit tests
uv run pytest -v

# Test /chat with optional system_prompt version
Invoke-RestMethod -Uri http://127.0.0.1:8000/chat -Method Post `
  -ContentType "application/json" `
  -Body '{"message": "Recommend a fantasy book with dragons.", "system_prompt": "structured_v1"}'

# Test /chat/tools (library lookup)
Invoke-RestMethod -Uri http://127.0.0.1:8000/chat/tools -Method Post `
  -ContentType "application/json" `
  -Body '{"message": "Is BOOK1001 available in the library?"}'
```

```bash
# Test live SSE streaming (/chat/stream)
curl -N -X POST http://127.0.0.1:8000/chat/stream \
  -H "Content-Type: application/json" \
  -d '{"message": "Count 1 to 5 briefly."}'
```
