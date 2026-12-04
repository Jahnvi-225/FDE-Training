from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from datetime import datetime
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
from src.services.embedding_service import EmbeddingService

logger = logging.getLogger("src.documents")

MAX_SEARCH_LIMIT = 100
CONNECT_TIMEOUT_SECONDS = 10
ALLOWED_TABLES = {"documents", "book_documents"}


def _validate_table(table_name: str) -> str:
    if table_name not in ALLOWED_TABLES:
        raise ValueError(f"Invalid table name: {table_name}")
    return table_name


@dataclass(frozen=True)
class SemanticSearchHit:
    """A single semantic search result ordered by cosine distance."""

    id: int
    content: str
    metadata: dict[str, Any] = field(default_factory=dict)
    created_at: datetime | None = None
    distance: float = 0.0
    similarity: float = 0.0


class DocumentService:
    """Stores documents and executes pgvector cosine-similarity search on Neon."""

    def __init__(self, embedding_service: EmbeddingService | None = None) -> None:
        self.embedding_service = embedding_service or EmbeddingService()

    @staticmethod
    def _get_dsn() -> str:
        if not DATABASE_URL:
            raise DatabaseNotConfiguredException(
                "DATABASE_URL is not configured. Add your Neon PostgreSQL URL to .env."
            )
        return DATABASE_URL

    @asynccontextmanager
    async def _connect(self) -> AsyncIterator[AsyncConnection[Any]]:
        dsn = self._get_dsn()
        try:
            conn = await AsyncConnection.connect(
                dsn,
                row_factory=dict_row,
                connect_timeout=CONNECT_TIMEOUT_SECONDS,
            )
        except psycopg.Error as exc:
            logger.error(f"[DocumentStore Connection Failed] {exc}")
            raise DocumentStoreException(f"Could not connect to Neon database: {exc}") from exc

        try:
            await register_vector_async(conn)
            yield conn
        finally:
            await conn.close()

    async def insert_document(
        self,
        content: str,
        metadata: dict[str, Any] | None = None,
        table_name: str = "documents",
    ) -> int:
        """Embed and persist a document into Neon, returning its row ID."""
        table = _validate_table(table_name)
        content = content.replace("\x00", "")
        if not content or not content.strip():
            raise ValueError("Document content must not be empty.")

        doc_metadata = dict(metadata or {})
        embedding = await self.embedding_service.embed_document(content)
        vector = Vector(embedding)
        insert_sql = f"""
            INSERT INTO {table} (content, embedding, metadata)
            VALUES (%(content)s, %(embedding)s, %(metadata)s)
            RETURNING id
        """

        start = time.perf_counter()
        try:
            async with self._connect() as conn, conn.cursor() as cur:
                await cur.execute(
                    insert_sql,
                    {
                        "content": content,
                        "embedding": vector,
                        "metadata": Jsonb(doc_metadata),
                    },
                )
                row = await cur.fetchone()
                await conn.commit()
        except DocumentStoreException:
            raise
        except psycopg.Error as exc:
            logger.error(f"[DocumentStore Insert Failed] {exc}")
            raise DocumentStoreException(f"Failed to insert document: {exc}") from exc

        if not row or "id" not in row:
            raise DocumentStoreException("Insert did not return a document id.")

        latency_ms = (time.perf_counter() - start) * 1000
        logger.info(
            f"[DocumentStore Insert] ID: {row['id']} | Dimensions: {len(embedding)} | Latency: {latency_ms:.1f}ms"
        )
        return int(row["id"])

    async def semantic_search(
        self,
        query: str,
        limit: int = 5,
        metadata_filters: dict[str, Any] | None = None,
        table_name: str = "documents",
    ) -> list[SemanticSearchHit]:
        """Return documents ordered by pgvector cosine similarity (closest first)."""
        table = _validate_table(table_name)
        if not query or not query.strip():
            raise ValueError("Search query must not be empty.")
        if limit <= 0 or limit > MAX_SEARCH_LIMIT:
            raise ValueError(f"Search limit must be between 1 and {MAX_SEARCH_LIMIT}.")

        embedding = await self.embedding_service.embed_query(query)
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
            FROM {table}
        """
        if metadata_filters:
            sql += " WHERE metadata @> %(filters)s"
            params["filters"] = Jsonb(dict(metadata_filters))
        sql += " ORDER BY embedding <=> %(query_embedding)s LIMIT %(limit)s"

        start = time.perf_counter()
        try:
            async with self._connect() as conn, conn.cursor() as cur:
                await cur.execute(sql, params)
                rows = await cur.fetchall()
        except DocumentStoreException:
            raise
        except psycopg.Error as exc:
            logger.error(f"[DocumentStore Search Failed] {exc}")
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
            f"[DocumentStore Search] QueryLen: {len(query)} | Hits: {len(hits)} | "
            f"Filtered: {bool(metadata_filters)} | Latency: {latency_ms:.1f}ms"
        )
        return hits
