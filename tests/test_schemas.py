import pytest
from pydantic import ValidationError
from src.schemas import ChatRequest, TokenUsage, ChatResponse, ErrorResponse
from datetime import datetime, timezone


def test_valid_chat_request():
    req = ChatRequest(message="What is Python?")
    assert req.message == "What is Python?"
    assert req.system_prompt is None


@pytest.mark.parametrize("version", ["book_v1", "book_v2", "book_v3", "structured_v1"])
def test_chat_request_valid_prompt_versions(version):
    req = ChatRequest(message="Recommend a book", system_prompt=version)
    assert req.system_prompt == version


def test_chat_request_invalid_prompt_version():
    with pytest.raises(ValidationError):
        ChatRequest(message="Test", system_prompt="nonexistent_v99")


def test_chat_request_requires_message():
    with pytest.raises(ValidationError):
        ChatRequest()


def test_token_usage_schema():
    usage = TokenUsage(prompt_tokens=10, completion_tokens=25, total_tokens=35)
    assert usage.prompt_tokens == 10
    assert usage.completion_tokens == 25
    assert usage.total_tokens == 35


def test_chat_response_schema():
    resp = ChatResponse(
        response="Hello world",
        model_used="openai/gpt-oss-120b",
        provider="Groq",
        usage=TokenUsage(prompt_tokens=5, completion_tokens=5, total_tokens=10),
        latency_seconds=0.35,
    )
    assert resp.response == "Hello world"
    assert resp.latency_seconds == 0.35


def test_error_response_schema():
    err = ErrorResponse(
        error="Test error",
        error_type="test_type",
        status_code=400,
        timestamp=datetime.now(timezone.utc),
    )
    assert err.status_code == 400
