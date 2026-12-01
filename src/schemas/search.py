from datetime import datetime
from typing import Any
from pydantic import BaseModel, ConfigDict, Field


class DocumentItem(BaseModel):
    id: int | None = Field(default=None, description="Database document ID")
    content: str = Field(..., description="Document text content")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Document metadata")
    rank: float | None = Field(default=None, description="PostgreSQL ts_rank relevance score")


class KeywordSearchResponse(BaseModel):
    keyword: str = Field(..., description="Normalized search keyword")
    total_results: int = Field(..., description="Number of matching documents")
    results: list[DocumentItem] = Field(
        default_factory=list, description="List of matching sample documents"
    )


class SemanticSearchRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "query": "I want a self-help book recommendation",
            }
        }
    )

    query: str = Field(
        ...,
        min_length=1,
        max_length=1000,
        description="Natural-language search query",
        examples=["I want a self-help book recommendation"],
    )
    limit: int = Field(default=5, ge=1, le=100, description="Maximum number of results to return")
    metadata_filters: dict[str, str | int | bool] | None = Field(
        default=None,
        description="Optional JSONB metadata filter (e.g. {'category': 'book_recommendations'})",
        examples=[None],
    )


class SemanticSearchResult(BaseModel):
    id: int = Field(..., description="Database document ID")
    content: str = Field(..., description="Document text content")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Document metadata")
    created_at: datetime | None = Field(default=None, description="Creation timestamp")
    similarity: float = Field(..., description="Cosine similarity score (1 - cosine_distance)")


class SemanticSearchResponse(BaseModel):
    query: str = Field(..., description="Original search query")
    total_results: int = Field(..., description="Number of matching documents returned")
    results: list[SemanticSearchResult] = Field(
        default_factory=list, description="Documents ordered by highest semantic similarity"
    )
