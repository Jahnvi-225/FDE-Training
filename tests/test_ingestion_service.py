from unittest.mock import AsyncMock, MagicMock
import pytest

from src.services.ingestion_service import IngestionService


@pytest.mark.asyncio
async def test_ingest_text_chunks_and_inserts():
    mock_doc_svc = MagicMock()
    mock_doc_svc.insert_document = AsyncMock(return_value=1)

    svc = IngestionService(document_service=mock_doc_svc)
    text = " ".join(f"word{i}" for i in range(60))
    ids = await svc.ingest_text(
        content=text,
        metadata={"source": "policy.pdf"},
        chunk_size=25,
        chunk_overlap=5,
    )

    assert len(ids) > 1
    assert mock_doc_svc.insert_document.await_count == len(ids)


@pytest.mark.asyncio
async def test_ingest_documents_batch():
    mock_doc_svc = MagicMock()
    mock_doc_svc.insert_document = AsyncMock(side_effect=[10, 11])

    svc = IngestionService(document_service=mock_doc_svc)
    summary = await svc.ingest_documents(
        documents=[
            {"content": "Short policy document one.", "metadata": {"source": "a.pdf"}},
            {"content": "Short policy document two.", "metadata": {"source": "b.pdf"}},
        ],
        chunk_size=300,
        chunk_overlap=50,
    )

    assert summary == {"documents_processed": 2, "chunks_inserted": 2}
