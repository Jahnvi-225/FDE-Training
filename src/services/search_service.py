from contextlib import asynccontextmanager
import logging
import time
from typing import Any, AsyncIterator

from pgvector import Vector
from pgvector.psycopg import register_vector_async
import psycopg
from psycopg import AsyncConnection
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from src.core.config import DATABASE_URL
from src.core.exceptions import DatabaseNotConfiguredException, DocumentStoreException
from src.schemas.search import DocumentItem, KeywordSearchResponse
from src.services.document_service import SemanticSearchHit
from src.services.embedding_service import EmbeddingService

logger = logging.getLogger("src.search")

CONNECT_TIMEOUT_SECONDS = 10
MAX_SEARCH_LIMIT = 100
ALLOWED_TABLES = {"documents", "book_documents"}

# Full-text search SQL. Uses plainto_tsquery('english', ...) so callers can
# pass plain keywords or full natural-language sentences; ts_rank orders results.
_TSQUERY_SEARCH_SQL = """
    SELECT
        id,
        content,
        metadata,
        ts_rank(
            to_tsvector('english', content || ' ' || COALESCE(metadata::text, '')),
            plainto_tsquery('english', %(query)s)
        ) AS rank
    FROM {table_name}
    WHERE to_tsvector('english', content || ' ' || COALESCE(metadata::text, ''))
          @@ plainto_tsquery('english', %(query)s)
    ORDER BY rank DESC
    LIMIT %(limit)s
"""


class SearchService:
    """Service for full-text keyword search on Neon PostgreSQL using tsquery."""

    @staticmethod
    def _get_dsn() -> str:
        if not DATABASE_URL:
            raise DatabaseNotConfiguredException(
                "DATABASE_URL is not configured. Add your Neon PostgreSQL URL to .env."
            )
        return DATABASE_URL

    @classmethod
    @asynccontextmanager
    async def _connect(cls) -> AsyncIterator[AsyncConnection[Any]]:
        dsn = cls._get_dsn()
        try:
            conn = await AsyncConnection.connect(
                dsn,
                row_factory=dict_row,
                connect_timeout=CONNECT_TIMEOUT_SECONDS,
            )
        except psycopg.Error as exc:
            logger.error(f"[KeywordSearch Connection Failed] {exc}")
            raise DocumentStoreException(f"Could not connect to Neon database: {exc}") from exc

        try:
            yield conn
        finally:
            await conn.close()

    @classmethod
    async def search_by_keyword(
        cls,
        keyword: str,
        limit: int = 5,
        table_name: str = "documents",
    ) -> KeywordSearchResponse:
        """Perform PostgreSQL full-text search (plainto_tsquery + ts_rank) on Neon."""
        if table_name not in ALLOWED_TABLES:
            raise ValueError(f"Invalid table name: {table_name}")
        cleaned = keyword.strip()
        if not cleaned:
            raise ValueError("keyword must be a non-empty string")
        if limit <= 0 or limit > MAX_SEARCH_LIMIT:
            raise ValueError(f"Search limit must be between 1 and {MAX_SEARCH_LIMIT}.")

        sql = _TSQUERY_SEARCH_SQL.format(table_name=table_name)

        start = time.perf_counter()
        try:
            async with cls._connect() as conn, conn.cursor() as cur:
                await cur.execute(sql, {"query": cleaned, "limit": limit})
                rows = await cur.fetchall()
        except DocumentStoreException:
            raise
        except psycopg.Error as exc:
            logger.error(f"[KeywordSearch Query Failed] {exc}")
            raise DocumentStoreException(f"Failed to execute keyword search: {exc}") from exc

        matches = [
            DocumentItem(
                id=int(row["id"]),
                content=row["content"],
                metadata=row["metadata"] or {},
                rank=float(row["rank"]),
            )
            for row in rows
        ]

        latency_ms = (time.perf_counter() - start) * 1000
        logger.info(
            f"[Keyword Search (tsquery)] Keyword: '{cleaned}' | Matches: {len(matches)} | Latency: {latency_ms:.1f}ms"
        )
        return KeywordSearchResponse(
            keyword=cleaned,
            total_results=len(matches),
            results=matches,
        )

    @classmethod
    async def semantic_search(
        cls,
        query: str,
        limit: int = 5,
        metadata_filters: dict[str, Any] | None = None,
        table_name: str = "documents",
        embedding_service: EmbeddingService | None = None,
    ) -> list[SemanticSearchHit]:
        """Return documents ordered by pgvector cosine similarity (closest first)."""
        if table_name not in ALLOWED_TABLES:
            raise ValueError(f"Invalid table name: {table_name}")
        if not query or not query.strip():
            raise ValueError("Search query must not be empty.")
        if limit <= 0 or limit > MAX_SEARCH_LIMIT:
            raise ValueError(f"Search limit must be between 1 and {MAX_SEARCH_LIMIT}.")

        embed_svc = embedding_service or EmbeddingService()
        embedding = await embed_svc.embed_query(query)
        vector = Vector(embedding)

        params: dict[str, Any] = {"query_embedding": vector, "limit": limit}
        sql = f"""
            SELECT
                id,
                content,
                metadata,
                created_at,
                embedding <=> %(query_embedding)s AS distance,
                1 - (embedding <=> %(query_embedding)s) AS similarity
            FROM {table_name}
        """
        if metadata_filters:
            sql += " WHERE metadata @> %(filters)s"
            params["filters"] = Jsonb(dict(metadata_filters))
        sql += " ORDER BY embedding <=> %(query_embedding)s LIMIT %(limit)s"

        start = time.perf_counter()
        try:
            async with cls._connect() as conn:
                await register_vector_async(conn)
                async with conn.cursor() as cur:
                    await cur.execute(sql, params)
                    rows = await cur.fetchall()
        except DocumentStoreException:
            raise
        except psycopg.Error as exc:
            logger.error(f"[SemanticSearch Query Failed] {exc}")
            raise DocumentStoreException(f"Failed to search documents: {exc}") from exc

        hits = [
            SemanticSearchHit(
                id=int(row["id"]),
                content=row["content"],
                metadata=row["metadata"] or {},
                created_at=row["created_at"],
                distance=float(row["distance"]),
                similarity=float(row["similarity"]),
            )
            for row in rows
        ]

        latency_ms = (time.perf_counter() - start) * 1000
        logger.info(
            f"[Semantic Search] QueryLen: {len(query)} | Hits: {len(hits)} | "
            f"Filtered: {bool(metadata_filters)} | Latency: {latency_ms:.1f}ms"
        )
        return hits
