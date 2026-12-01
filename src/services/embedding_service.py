import asyncio
import logging
import time
from typing import Literal

from google import genai
from google.genai import errors, types

from src.core.config import (
    EMBEDDING_DIMENSIONS,
    EMBEDDING_MODEL,
    GEMINI_API_KEY,
    REQUEST_TIMEOUT_SECONDS,
)
from src.core.exceptions import (
    AuthenticationException,
    LLMTimeoutException,
    ProviderAPIException,
)

logger = logging.getLogger("src.embedding")

TaskType = Literal["RETRIEVAL_DOCUMENT", "RETRIEVAL_QUERY"]


class EmbeddingService:
    """Generates 768-dimension Gemini embeddings for pgvector semantic search."""

    def __init__(self, timeout: float = REQUEST_TIMEOUT_SECONDS) -> None:
        self.timeout = timeout
        self.model = EMBEDDING_MODEL
        self.dimensions = EMBEDDING_DIMENSIONS
        self._client: genai.Client | None = None

    def _get_client(self) -> genai.Client:
        if not GEMINI_API_KEY:
            raise AuthenticationException(
                "Gemini API key not configured. Set GEMINI_API_KEY in your .env file."
            )
        if self._client is None:
            self._client = genai.Client(
                api_key=GEMINI_API_KEY,
                http_options=types.HttpOptions(timeout=int(self.timeout * 1000)),
            )
        return self._client

    async def embed_document(self, content: str) -> list[float]:
        """Generate embedding for document storage (RETRIEVAL_DOCUMENT)."""
        return await self._embed(content, "RETRIEVAL_DOCUMENT")

    async def embed_query(self, query: str) -> list[float]:
        """Generate embedding for search query (RETRIEVAL_QUERY)."""
        return await self._embed(query, "RETRIEVAL_QUERY")

    async def _embed(self, text: str, task_type: TaskType) -> list[float]:
        if not text or not text.strip():
            raise ValueError("Text to embed must not be empty.")

        client = self._get_client()
        start = time.perf_counter()

        try:
            response = await asyncio.wait_for(
                client.aio.models.embed_content(
                    model=self.model,
                    contents=text,
                    config=types.EmbedContentConfig(
                        task_type=task_type,
                        output_dimensionality=self.dimensions,
                    ),
                ),
                timeout=self.timeout,
            )
        except (asyncio.TimeoutError, TimeoutError) as exc:
            latency_ms = (time.perf_counter() - start) * 1000
            logger.error(
                f"[Embedding Timeout] Model: {self.model} | Task: {task_type} | Latency: {latency_ms:.1f}ms"
            )
            raise LLMTimeoutException("Gemini embedding request timed out.") from exc
        except errors.ClientError as exc:
            latency_ms = (time.perf_counter() - start) * 1000
            status = 429 if exc.code == 429 else (401 if exc.code in (401, 403) else 502)
            logger.error(
                f"[Embedding ClientError] Model: {self.model} | Status: {exc.code} | Latency: {latency_ms:.1f}ms | {exc}"
            )
            if status == 401:
                raise AuthenticationException(f"Gemini Authentication Failed: {exc}") from exc
            raise ProviderAPIException("Gemini", str(exc), status_code=status) from exc
        except errors.APIError as exc:
            latency_ms = (time.perf_counter() - start) * 1000
            logger.error(
                f"[Embedding APIError] Model: {self.model} | Latency: {latency_ms:.1f}ms | {exc}"
            )
            raise ProviderAPIException("Gemini", str(exc), status_code=502) from exc

        embeddings = getattr(response, "embeddings", None)
        if not embeddings or not getattr(embeddings[0], "values", None):
            raise ProviderAPIException("Gemini", "Gemini returned empty embeddings.", status_code=502)

        values = [float(v) for v in embeddings[0].values]
        if len(values) != self.dimensions:
            raise ProviderAPIException(
                "Gemini",
                f"Expected {self.dimensions} dimensions, got {len(values)}.",
                status_code=502,
            )

        latency_ms = (time.perf_counter() - start) * 1000
        logger.info(
            f"[Embedding Success] Model: {self.model} | Task: {task_type} | "
            f"Dimensions: {len(values)} | Latency: {latency_ms:.1f}ms"
        )
        return values
