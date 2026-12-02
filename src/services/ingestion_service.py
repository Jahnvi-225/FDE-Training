import logging
from typing import Any

from src.services.chunking_service import chunk_text
from src.services.document_service import DocumentService

logger = logging.getLogger("src.ingestion")


class IngestionService:
    """Service for chunking documents, generating embeddings, and ingesting them into Neon."""

    def __init__(self, document_service: DocumentService | None = None) -> None:
        self.document_service = document_service or DocumentService()

    async def ingest_text(
        self,
        content: str,
        metadata: dict[str, Any] | None = None,
        chunk_size: int = 300,
        chunk_overlap: int = 50,
    ) -> list[int]:
        """Chunk text, embed each chunk, and persist into Neon PostgreSQL."""
        chunks = chunk_text(content, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
        inserted_ids: list[int] = []
        base_meta = dict(metadata or {})

        for ch in chunks:
            chunk_meta = {
                **base_meta,
                "chunk_index": ch.chunk_index,
                "token_count": ch.token_count,
                "chunk_size": chunk_size,
                "chunk_overlap": chunk_overlap,
            }
            doc_id = await self.document_service.insert_document(
                content=ch.content,
                metadata=chunk_meta,
            )
            inserted_ids.append(doc_id)

        logger.info(
            f"[Ingestion] Ingested {len(inserted_ids)} chunks (chunk_size={chunk_size}, overlap={chunk_overlap})"
        )
        return inserted_ids

    async def ingest_documents(
        self,
        documents: list[dict[str, Any]],
        chunk_size: int = 300,
        chunk_overlap: int = 50,
    ) -> dict[str, int]:
        """Chunk, embed, and ingest a batch of documents into Neon."""
        total_chunks = 0
        for doc in documents:
            ids = await self.ingest_text(
                content=doc.get("content", ""),
                metadata=doc.get("metadata"),
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap,
            )
            total_chunks += len(ids)

        return {
            "documents_processed": len(documents),
            "chunks_inserted": total_chunks,
        }
