from unittest.mock import AsyncMock, MagicMock, patch
import pytest

from src.core.exceptions import AuthenticationException, DatabaseNotConfiguredException
from src.services.document_service import DocumentService, SemanticSearchHit
from src.services.embedding_service import EmbeddingService


@pytest.mark.asyncio
async def test_embedding_service_missing_key():
    svc = EmbeddingService()
    with patch("src.services.embedding_service.GEMINI_API_KEY", ""):
        with pytest.raises(AuthenticationException):
            await svc.embed_query("fantasy books")


@pytest.mark.asyncio
async def test_embedding_service_empty_text():
    svc = EmbeddingService()
    with pytest.raises(ValueError):
        await svc.embed_query("   ")


@pytest.mark.asyncio
async def test_document_service_missing_database_url():
    mock_embed = MagicMock()
    mock_embed.embed_query = AsyncMock(return_value=[0.1] * 768)
    svc = DocumentService(embedding_service=mock_embed)
    with patch("src.services.document_service.DATABASE_URL", ""):
        with pytest.raises(DatabaseNotConfiguredException):
            await svc.semantic_search("fantasy")


@pytest.mark.asyncio
async def test_document_service_invalid_inputs():
    svc = DocumentService(embedding_service=MagicMock())
    with pytest.raises(ValueError):
        await svc.semantic_search("   ")
    with pytest.raises(ValueError):
        await svc.semantic_search("fantasy", limit=0)
    with pytest.raises(ValueError):
        await svc.semantic_search("fantasy", limit=500)


@pytest.mark.asyncio
async def test_document_service_semantic_search_mocked():
    mock_embed = MagicMock()
    mock_embed.embed_query = AsyncMock(return_value=[0.1] * 768)

    fake_row = {
        "id": 1,
        "content": "Can you recommend a fantasy book with dragons?",
        "metadata": {"category": "book_recommendations", "source": "web"},
        "created_at": None,
        "distance": 0.12,
        "similarity": 0.88,
    }

    fake_cursor = AsyncMock()
    fake_cursor.execute = AsyncMock()
    fake_cursor.fetchall = AsyncMock(return_value=[fake_row])
    fake_cursor.__aenter__ = AsyncMock(return_value=fake_cursor)
    fake_cursor.__aexit__ = AsyncMock(return_value=False)

    fake_conn = MagicMock()
    fake_conn.cursor = MagicMock(return_value=fake_cursor)

    svc = DocumentService(embedding_service=mock_embed)

    class _FakeConnect:
        async def __aenter__(self):
            return fake_conn

        async def __aexit__(self, *args):
            return False

    with patch.object(svc, "_connect", return_value=_FakeConnect()):
        hits = await svc.semantic_search("dragons", limit=3, metadata_filters={"category": "book_recommendations"})

    assert len(hits) == 1
    assert isinstance(hits[0], SemanticSearchHit)
    assert hits[0].id == 1
    assert hits[0].similarity == 0.88
    mock_embed.embed_query.assert_awaited_once_with("dragons")
