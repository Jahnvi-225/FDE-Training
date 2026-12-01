"""Apply SQL migration and seed SAMPLE_DOCUMENTS into Neon PostgreSQL."""

import asyncio
import sys
from pathlib import Path

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

import psycopg

from src.core.config import DATABASE_URL
from src.data.sample_documents import SAMPLE_DOCUMENTS
from src.services.document_service import DocumentService


async def apply_migration() -> None:
    """Create the pgvector extension, documents table, and indexes."""
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is not configured in .env")

    migration_path = Path(__file__).resolve().parent.parent / "migrations" / "001_create_documents.sql"
    sql = migration_path.read_text(encoding="utf-8")

    async with await psycopg.AsyncConnection.connect(DATABASE_URL, autocommit=True) as conn:
        await conn.execute(sql)
    print("Migration applied successfully.")


async def main() -> None:
    await apply_migration()
    document_service = DocumentService()
    inserted = 0
    failed = 0

    for doc in SAMPLE_DOCUMENTS:
        try:
            doc_id = await document_service.insert_document(
                content=doc["content"],
                metadata=doc["metadata"],
            )
            inserted += 1
            print(f"Inserted ID={doc_id} | category={doc['metadata'].get('category')}")
        except Exception as exc:
            failed += 1
            print(f"Failed to insert document: {exc}")

    print(f"\nSeeding complete: {inserted} inserted, {failed} failed.")


if __name__ == "__main__":
    asyncio.run(main())
