from fastapi import APIRouter, status

from src.schemas.chat import ChatRequest, ChatResponse
from src.schemas.error import ErrorResponse
from src.services.llm_service import LLMService

router = APIRouter(tags=["Chat"])


@router.post(
    "/chat",
    response_model=ChatResponse,
    status_code=status.HTTP_200_OK,
    summary="Multi-provider LLM chat completion",
    description="Dispatches prompt to the configured LLM (OpenAI, Anthropic, or Groq) with timeouts and logging.",
    responses={
        400: {"model": ErrorResponse, "description": "Unsupported model"},
        401: {"model": ErrorResponse, "description": "Authentication / missing API key"},
        429: {"model": ErrorResponse, "description": "Provider rate limit"},
        502: {"model": ErrorResponse, "description": "Downstream provider API error"},
        504: {"model": ErrorResponse, "description": "Provider call timed out"},
    },
)
async def chat(request: ChatRequest) -> ChatResponse:
    return await LLMService.generate(
        message=request.message,
        model=request.model,
        system_prompt=request.system_prompt,
        max_tokens=request.max_tokens or 1024,
        temperature=request.temperature if request.temperature is not None else 0.7,
    )
