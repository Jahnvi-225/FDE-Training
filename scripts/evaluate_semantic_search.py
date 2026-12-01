"""Evaluate semantic search quality with representative book discovery queries."""

import asyncio
import sys

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from src.services.document_service import DocumentService

EVALUATION_QUERIES: list[dict[str, str]] = [
    {
        "category": "book_recommendations",
        "query": "I want a story with wizards, mythical creatures, and epic quests.",
    },
    {
        "category": "genre_discovery",
        "query": "Looking for an easy sci-fi read about spaceships and future tech.",
    },
    {
        "category": "similar_books",
        "query": "Psychological thrillers like The Silent Patient.",
    },
    {
        "category": "self_help",
        "query": "How can I build better daily routines and boost my self-confidence?",
    },
    {
        "category": "educational_books",
        "query": "Beginner coding guide to learn Python with hands-on exercises.",
    },
    {
        "category": "series_reading_order",
        "query": "Which Percy Jackson book comes first?",
    },
]


async def main() -> None:
    document_service = DocumentService()
    print("=" * 80)
    print("SEMANTIC SEARCH EVALUATION")
    print("=" * 80)

    for item in EVALUATION_QUERIES:
        query = item["query"]
        expected = item["category"]
        print(f"\nQuery [expected={expected}]: {query}")
        print("-" * 80)

        results = await document_service.semantic_search(query=query, limit=3)
        for idx, hit in enumerate(results, 1):
            cat = hit.metadata.get("category", "unknown")
            print(f"  {idx}. ID={hit.id} | Category={cat} | Similarity={hit.similarity:.4f}")
            print(f"     {hit.content}")


if __name__ == "__main__":
    asyncio.run(main())
