from fastapi import APIRouter, HTTPException, Query, status

from src.schemas.search import KeywordSearchResponse
from src.services.search_service import SearchService

router = APIRouter(tags=["Search"])


@router.get(
    "/search",
    response_model=KeywordSearchResponse,
    status_code=status.HTTP_200_OK,
    summary="Keyword search in sample documents",
    description="Searches `SAMPLE_DOCUMENTS` (content and metadata) using a case-insensitive `keyword` query parameter.",
)
async def search_documents(
    keyword: str = Query(
        ...,
        min_length=1,
        description="Keyword to search for in sample documents.",
        examples=["fantasy"],
    ),
) -> KeywordSearchResponse:
    try:
        return SearchService.search_by_keyword(keyword)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
