from typing import Any
from pydantic import BaseModel, Field


class DocumentItem(BaseModel):
    content: str = Field(..., description="Document text content")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Document metadata")


class KeywordSearchResponse(BaseModel):
    keyword: str = Field(..., description="Normalized search keyword")
    total_results: int = Field(..., description="Number of matching documents")
    results: list[DocumentItem] = Field(
        default_factory=list, description="List of matching sample documents"
    )
