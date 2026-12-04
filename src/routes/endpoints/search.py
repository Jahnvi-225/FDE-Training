from fastapi import APIRouter, HTTPException, Query, status

from src.schemas.error import ErrorResponse
from src.schemas.search import (
    KeywordSearchResponse,
    SemanticSearchRequest,
    SemanticSearchResponse,
    SemanticSearchResult,
)
from src.services.document_service import DocumentService
from src.services.search_service import SearchService

router = APIRouter(tags=["Search"])
document_service = DocumentService()


@router.get(
    "/search",
    response_model=KeywordSearchResponse,
    status_code=status.HTTP_200_OK,
    summary="Full-text keyword search using PostgreSQL tsquery",
    description=(
        "Searches `documents` in Neon PostgreSQL using `plainto_tsquery('english', keyword)` and `ts_rank`. "
        "Supports whole-sentence queries for direct comparison with `/search/semantic`."
    ),
)
async def search_documents(
    keyword: str = Query(
        ...,
        min_length=1,
        description="Keyword or full sentence to search using PostgreSQL tsquery.",
        examples=["I want a fantasy adventure with dragons and magic"],
    ),
    limit: int = Query(
        default=5,
        ge=1,
        le=100,
        description="Maximum number of results to return.",
    ),
) -> KeywordSearchResponse:
    try:
        return await SearchService.search_by_keyword(keyword, limit=limit, table_name="book_documents")
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.post(
    "/search/semantic",
    response_model=SemanticSearchResponse,
    status_code=status.HTTP_200_OK,
    summary="Semantic search using Neon pgvector & Gemini embeddings",
    description=(
        "Embeds the `query` with Gemini and returns the most semantically similar documents from Neon PostgreSQL. "
        "`limit` defaults to 5 (no need to pass it every time), and `metadata_filters` is optional."
    ),
    responses={
        400: {"model": ErrorResponse, "description": "Invalid query or limit"},
        401: {"model": ErrorResponse, "description": "Missing or invalid Gemini API key"},
        502: {"model": ErrorResponse, "description": "Database or embedding provider error"},
        503: {"model": ErrorResponse, "description": "DATABASE_URL not configured"},
        504: {"model": ErrorResponse, "description": "Embedding request timed out"},
    },
)
async def semantic_search(request: SemanticSearchRequest) -> SemanticSearchResponse:
    try:
        hits = await document_service.semantic_search(
            query=request.query,
            limit=request.limit,
            metadata_filters=request.metadata_filters,
            table_name="book_documents",
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    return SemanticSearchResponse(
        query=request.query,
        total_results=len(hits),
        results=[
            SemanticSearchResult(
                id=hit.id,
                content=hit.content,
                metadata=hit.metadata,
                created_at=hit.created_at,
                similarity=hit.similarity,
            )
            for hit in hits
        ],
    )
