from fastapi import APIRouter, status
from fastapi.responses import StreamingResponse

from src.schemas.chat import ChatRequest, ChatResponse, ChatToolResponse
from src.schemas.error import ErrorResponse
from src.services.llm_service import LLMService
from src.data.books_tool import TOOL_DEFINITIONS

router = APIRouter(tags=["Chat"])


@router.post(
    "/chat",
    response_model=ChatResponse,
    status_code=status.HTTP_200_OK,
    summary="Groq LLM chat completion",
    description="Dispatches prompt to Groq (`openai/gpt-oss-120b`) with hardcoded max_tokens=1024 and optional system_prompt version.",
    responses={
        401: {"model": ErrorResponse, "description": "Authentication / missing API key"},
        429: {"model": ErrorResponse, "description": "Provider rate limit"},
        502: {"model": ErrorResponse, "description": "Downstream provider API error"},
        504: {"model": ErrorResponse, "description": "Provider call timed out"},
    },
)
async def chat(request: ChatRequest) -> ChatResponse:
    return await LLMService.generate(
        message=request.message,
        system_prompt=request.system_prompt,
    )


@router.post(
    "/chat/tools",
    response_model=ChatToolResponse,
    status_code=status.HTTP_200_OK,
    summary="Groq LLM chat completion with book lookup tools",
    description="Dispatches prompt to Groq (`openai/gpt-oss-120b`) with `lookup_book` tool-calling support.",
    responses={
        401: {"model": ErrorResponse, "description": "Authentication / missing API key"},
        429: {"model": ErrorResponse, "description": "Provider rate limit"},
        502: {"model": ErrorResponse, "description": "Downstream provider API error"},
        504: {"model": ErrorResponse, "description": "Provider call timed out"},
    },
)
async def chat_tools(request: ChatRequest) -> ChatToolResponse:
    return await LLMService.generate_with_tools(
        message=request.message,
        tool_definitions=TOOL_DEFINITIONS,
        system_prompt=request.system_prompt,
    )


@router.post(
    "/chat/stream",
    status_code=status.HTTP_200_OK,
    summary="Groq LLM live streaming chat completion",
    description="Streams tokens live from Groq (`openai/gpt-oss-120b`) as Server-Sent Events (SSE).",
)
async def chat_stream(request: ChatRequest) -> StreamingResponse:
    return StreamingResponse(
        LLMService.stream_generate(
            message=request.message,
            system_prompt=request.system_prompt,
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )
