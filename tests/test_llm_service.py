import pytest
from unittest.mock import patch, AsyncMock
from src.services.llm_service import LLMService
from src.core.config import HARDCODED_MODEL
from src.core.exceptions import LLMTimeoutException
from src.prompts import PROMPT_VERSIONS


@pytest.mark.asyncio
async def test_generate_success_mocked_groq_without_system_prompt():
    with patch.object(
        LLMService, "_call_groq", new=AsyncMock(return_value=("Mocked Groq response", 15, 30))
    ) as mock_groq:
        res = await LLMService.generate(message="Hello")
        mock_groq.assert_awaited_once_with(HARDCODED_MODEL, "Hello", None)
        assert res.response == "Mocked Groq response"
        assert res.model_used == "openai/gpt-oss-120b"
        assert res.provider == "Groq"
        assert res.usage.prompt_tokens == 15
        assert res.usage.completion_tokens == 30
        assert res.usage.total_tokens == 45


@pytest.mark.asyncio
async def test_generate_success_mocked_groq_with_system_prompt():
    with patch.object(
        LLMService, "_call_groq", new=AsyncMock(return_value=("Structured response", 20, 40))
    ) as mock_groq:
        res = await LLMService.generate(message="Recommend a book", system_prompt="book_v3")
        mock_groq.assert_awaited_once_with(
            HARDCODED_MODEL, "Recommend a book", PROMPT_VERSIONS["book_v3"]
        )
        assert res.response == "Structured response"


@pytest.mark.asyncio
async def test_generate_timeout_handling():
    with patch.object(LLMService, "_call_groq", side_effect=TimeoutError("Request timed out")):
        with pytest.raises(LLMTimeoutException):
            await LLMService.generate(message="Test")


@pytest.mark.asyncio
async def test_generate_with_tools_success():
    with patch.object(
        LLMService,
        "_call_groq_with_tools",
        new=AsyncMock(return_value=("Atomic Habits has 3 copies available.", 40, 20, ["lookup_book"])),
    ):
        res = await LLMService.generate_with_tools(
            message="Check BOOK1001 availability",
            tool_definitions=[{"type": "function", "function": {"name": "lookup_book"}}],
        )
        assert res.response == "Atomic Habits has 3 copies available."
        assert res.tools_used == ["lookup_book"]
        assert res.usage.total_tokens == 60


@pytest.mark.asyncio
async def test_generate_with_tools_timeout():
    with patch.object(
        LLMService, "_call_groq_with_tools", side_effect=TimeoutError("Tool call timed out")
    ):
        with pytest.raises(LLMTimeoutException):
            await LLMService.generate_with_tools(
                message="Check BOOK1001",
                tool_definitions=[],
            )


@pytest.mark.asyncio
async def test_stream_generate_success():
    from types import SimpleNamespace

    async def fake_stream():
        for word in ["Hello", " world", "!"]:
            yield SimpleNamespace(
                choices=[SimpleNamespace(delta=SimpleNamespace(content=word))],
                usage=None,
            )

    fake_client = SimpleNamespace(
        chat=SimpleNamespace(
            completions=SimpleNamespace(create=AsyncMock(return_value=fake_stream()))
        )
    )
    with patch.object(LLMService, "_get_groq_client", return_value=fake_client):
        chunks = [c async for c in LLMService.stream_generate(message="Say hi")]
        assert len(chunks) == 4
        assert '"token": "Hello"' in chunks[0]
        assert '"token": " world"' in chunks[1]
        assert '"token": "!"' in chunks[2]
        assert '"done": true' in chunks[3]
