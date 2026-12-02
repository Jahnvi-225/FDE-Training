from fastapi import APIRouter, HTTPException, status

from src.schemas.error import ErrorResponse
from src.schemas.rag import RagRequest, RagResponse
from src.services.rag_service import RagService

router = APIRouter(tags=["RAG"])
rag_service = RagService()


@router.post(
    "/rag/answer",
    response_model=RagResponse,
    status_code=status.HTTP_200_OK,
    summary="Grounded RAG answer with hybrid search, RRF reranking, PII masking, and citations",
    description=(
        "Performs hybrid retrieval (Neon pgvector semantic + PostgreSQL tsquery keyword), "
        "deduplicates & reranks chunks with RRF, masks PII, guards against prompt injection, "
        "and generates a grounded answer with [Source N] citations."
    ),
    responses={
        400: {"model": ErrorResponse, "description": "Invalid query or prompt injection detected"},
        401: {"model": ErrorResponse, "description": "Missing or invalid API key"},
        502: {"model": ErrorResponse, "description": "Database or LLM provider error"},
        503: {"model": ErrorResponse, "description": "DATABASE_URL not configured"},
        504: {"model": ErrorResponse, "description": "Request timed out"},
    },
)
async def rag_answer(request: RagRequest) -> RagResponse:
    try:
        return await rag_service.answer(
            query=request.query,
            limit=request.limit,
            metadata_filters=request.metadata_filters,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
