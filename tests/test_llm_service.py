import pytest
from unittest.mock import patch, AsyncMock
from src.services.llm_service import LLMService
from src.core.config import HARDCODED_MODEL
from src.core.exceptions import LLMTimeoutException


@pytest.mark.asyncio
async def test_generate_success_mocked_groq():
    with patch.object(
        LLMService, "_call_groq", new=AsyncMock(return_value=("Mocked Groq response", 15, 30))
    ) as mock_groq:
        res = await LLMService.generate(message="Hello")
        mock_groq.assert_awaited_once_with(HARDCODED_MODEL, "Hello")
        assert res.response == "Mocked Groq response"
        assert res.model_used == "openai/gpt-oss-120b"
        assert res.provider == "Groq"
        assert res.usage.prompt_tokens == 15
        assert res.usage.completion_tokens == 30
        assert res.usage.total_tokens == 45


@pytest.mark.asyncio
async def test_generate_timeout_handling():
    with patch.object(LLMService, "_call_groq", side_effect=TimeoutError("Request timed out")):
        with pytest.raises(LLMTimeoutException):
            await LLMService.generate(message="Test")
