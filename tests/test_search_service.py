from unittest.mock import AsyncMock, MagicMock, patch
import pytest

from src.core.exceptions import DatabaseNotConfiguredException
from src.services.search_service import SearchService


@pytest.mark.asyncio
async def test_search_by_keyword_missing_database_url():
    with patch("src.services.search_service.DATABASE_URL", ""):
        with pytest.raises(DatabaseNotConfiguredException):
            await SearchService.search_by_keyword("fantasy")


@pytest.mark.asyncio
async def test_search_by_keyword_blank_raises():
    with pytest.raises(ValueError):
        await SearchService.search_by_keyword("   ")


@pytest.mark.asyncio
async def test_search_by_keyword_invalid_limit_raises():
    with pytest.raises(ValueError):
        await SearchService.search_by_keyword("fantasy", limit=0)


@pytest.mark.asyncio
async def test_search_by_keyword_tsquery_mocked():
    fake_row = {
        "id": 1,
        "content": "Can you recommend a fantasy book with magical worlds, dragons, and an exciting adventure?",
        "metadata": {"category": "book_recommendations", "source": "web"},
        "rank": 0.2431,
    }

    fake_cursor = AsyncMock()
    fake_cursor.execute = AsyncMock()
    fake_cursor.fetchall = AsyncMock(return_value=[fake_row])
    fake_cursor.__aenter__ = AsyncMock(return_value=fake_cursor)
    fake_cursor.__aexit__ = AsyncMock(return_value=False)

    fake_conn = MagicMock()
    fake_conn.cursor = MagicMock(return_value=fake_cursor)

    class _FakeConnect:
        async def __aenter__(self):
            return fake_conn

        async def __aexit__(self, *args):
            return False

    with patch.object(SearchService, "_connect", return_value=_FakeConnect()):
        res = await SearchService.search_by_keyword("I want a fantasy adventure with dragons")

    assert res.keyword == "I want a fantasy adventure with dragons"
    assert res.total_results == 1
    assert res.results[0].id == 1
    assert res.results[0].rank == 0.2431
    assert "fantasy" in res.results[0].content.lower()


@pytest.mark.asyncio
async def test_semantic_search_invalid_inputs():
    with pytest.raises(ValueError):
        await SearchService.semantic_search("   ")
    with pytest.raises(ValueError):
        await SearchService.semantic_search("fantasy", limit=0)


@pytest.mark.asyncio
async def test_semantic_search_mocked():
    from src.services.document_service import SemanticSearchHit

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

    class _FakeConnect:
        async def __aenter__(self):
            return fake_conn

        async def __aexit__(self, *args):
            return False

    with patch.object(SearchService, "_connect", return_value=_FakeConnect()), \
         patch("src.services.search_service.register_vector_async", new=AsyncMock()):
        hits = await SearchService.semantic_search(
            "dragons",
            limit=3,
            metadata_filters={"category": "book_recommendations"},
            embedding_service=mock_embed,
        )

    assert len(hits) == 1
    assert isinstance(hits[0], SemanticSearchHit)
    assert hits[0].id == 1
    assert hits[0].similarity == 0.88
    mock_embed.embed_query.assert_awaited_once_with("dragons")
