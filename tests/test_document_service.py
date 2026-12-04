from unittest.mock import MagicMock, patch
import pytest

from src.core.exceptions import AuthenticationException, DatabaseNotConfiguredException
from src.services.document_service import DocumentService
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


def test_document_service_missing_database_url():
    svc = DocumentService(embedding_service=MagicMock())
    with patch("src.services.document_service.DATABASE_URL", ""):
        with pytest.raises(DatabaseNotConfiguredException):
            svc._get_dsn()
