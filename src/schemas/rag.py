from typing import Any
from pydantic import BaseModel, ConfigDict, Field

from src.schemas.chat import TokenUsage


class RagRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "query": "How many days of paid leave are employees entitled to?",
            }
        }
    )

    query: str = Field(..., min_length=1, max_length=1000, description="User question for RAG")
    limit: int = Field(default=5, ge=1, le=20, description="Max number of reranked chunks to use")
    metadata_filters: dict[str, str | int | bool] | None = Field(
        default=None,
        description="Optional JSONB metadata filter for semantic retrieval",
        examples=[None],
    )


class RagCitation(BaseModel):
    source_label: str = Field(..., description="Citation label used in the answer (e.g. 'Source 1')")
    id: int = Field(..., description="Database chunk ID")
    source: str = Field(..., description="Source document filename")
    chunk_index: int | None = Field(default=None, description="Chunk index within source document")
    score: float = Field(..., description="Combined RRF reranking score")
    snippet: str = Field(..., description="Short preview of the cited chunk")


class RagResponse(BaseModel):
    query: str
    answer: str
    citations: list[RagCitation] = Field(default_factory=list)
    model_used: str
    provider: str
    usage: TokenUsage
    latency_seconds: float
