from typing import Literal, Optional
from pydantic import BaseModel, Field

PromptVersion = Literal["book_v1", "book_v2", "book_v3", "structured_v1"]


class ChatRequest(BaseModel):
    message: str = Field(..., examples=["Explain quantum computing in two sentences."])
    system_prompt: Optional[PromptVersion] = Field(
        None,
        description="Optional system prompt version from src/prompts (book_v1, book_v2, book_v3, structured_v1).",
        examples=["book_v1"],
    )


class TokenUsage(BaseModel):
    prompt_tokens: int = Field(..., description="Number of tokens in the prompt")
    completion_tokens: int = Field(..., description="Number of tokens in the response")
    total_tokens: int = Field(..., description="Total tokens consumed")


class ChatResponse(BaseModel):
    response: str = Field(..., description="Generated text answer from the LLM")
    model_used: str = Field(..., description="Exact model name used for completion")
    provider: str = Field(..., description="Provider that serviced the request (Groq)")
    usage: TokenUsage = Field(..., description="Token breakdown for the request")
    latency_seconds: float = Field(..., description="Duration of the LLM call in seconds")


class ChatToolResponse(ChatResponse):
    tools_used: list[str] = Field(
        default_factory=list,
        description="List of tool names invoked during the completion.",
    )
