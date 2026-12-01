import logging

from src.data.sample_documents import SAMPLE_DOCUMENTS
from src.schemas.search import DocumentItem, KeywordSearchResponse

logger = logging.getLogger("src.search")


class SearchService:
    """Service for searching sample documents by keyword."""

    @staticmethod
    def search_by_keyword(keyword: str) -> KeywordSearchResponse:
        """Perform case-insensitive keyword search across sample documents."""
        cleaned = keyword.strip()
        if not cleaned:
            raise ValueError("keyword must be a non-empty string")

        needle = cleaned.lower()
        matches: list[DocumentItem] = []

        for doc in SAMPLE_DOCUMENTS:
            content = doc.get("content", "")
            metadata = doc.get("metadata", {})
            in_content = needle in content.lower()
            in_metadata = any(needle in str(val).lower() for val in metadata.values())

            if in_content or in_metadata:
                matches.append(DocumentItem(content=content, metadata=metadata))

        logger.info(f"[Keyword Search] Keyword: '{cleaned}' | Matches: {len(matches)}")
        return KeywordSearchResponse(
            keyword=cleaned,
            total_results=len(matches),
            results=matches,
        )
