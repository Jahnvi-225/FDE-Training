from datetime import datetime, timezone
from fastapi import APIRouter

from src.schemas.health import HealthResponse

router = APIRouter()


@router.get(
    "/health",
    response_model=HealthResponse,
    tags=["System"],
    summary="Health check endpoint",
)
async def health_check() -> HealthResponse:
    return HealthResponse(
        status="healthy",
        service="fde-training",
        version="0.1.0",
        timestamp=datetime.now(timezone.utc),
    )


@router.get("/", tags=["General"])
async def root():
    return {
        "message": "FDE Training Multi-Provider LLM API is operational.",
        "endpoints": {
            "chat": "POST /chat",
            "chat_tools": "POST /chat/tools",
            "chat_stream": "POST /chat/stream",
            "search": "GET /search?keyword=fantasy",
            "health": "GET /health",
            "docs": "GET /docs",
        },
    }
