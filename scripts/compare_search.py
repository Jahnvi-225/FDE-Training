"""Compare PostgreSQL tsquery keyword search vs. Neon pgvector semantic search across 10 inputs."""

import asyncio
from pathlib import Path
import sys
import time

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from src.services.document_service import DocumentService
from src.services.search_service import SearchService

TEST_QUERIES: list[dict[str, str]] = [
    {"id": "1", "label": "Fantasy / Synonyms", "query": "I want a story about wizards, spells, and mythical beasts."},
    {"id": "2", "label": "Emotional / Mood", "query": "Books that feel heartwarming and end on a hopeful note."},
    {"id": "3", "label": "Exact Author", "query": "Colleen Hoover"},
    {"id": "4", "label": "Exact Title", "query": "Atomic Habits"},
    {"id": "5", "label": "Paraphrased Career", "query": "I feel stuck in my job and want advice on starting over."},
    {"id": "6", "label": "Tech / Coding", "query": "Beginner-friendly resources to learn software development."},
    {"id": "7", "label": "Multi-Concept Finance", "query": "How to manage my paycheck, save, and start investing."},
    {"id": "8", "label": "Historical Context", "query": "WW2 stories based on true events"},
    {"id": "9", "label": "Typo Tolerance", "query": "Books about psycholgy and human behavior"},
    {"id": "10", "label": "Direct Phrase", "query": "fantasy book with magical worlds and dragons"},
]

OUTPUT_DOC = Path(__file__).resolve().parent.parent / "docs" / "search_comparison_results.md"


async def main() -> None:
    document_service = DocumentService()
    rows: list[dict] = []

    for item in TEST_QUERIES:
        query = item["query"]

        # 1. Keyword Search (PostgreSQL tsquery)
        t0 = time.perf_counter()
        kw_resp = await SearchService.search_by_keyword(query, limit=3)
        kw_latency_ms = round((time.perf_counter() - t0) * 1000, 1)

        # 2. Semantic Search (Gemini + Neon pgvector)
        t1 = time.perf_counter()
        sem_hits = await document_service.semantic_search(query, limit=3)
        sem_latency_ms = round((time.perf_counter() - t1) * 1000, 1)

        rows.append(
            {
                "id": item["id"],
                "label": item["label"],
                "query": query,
                "kw_hits": kw_resp.total_results,
                "kw_latency_ms": kw_latency_ms,
                "kw_top": kw_resp.results[0].content if kw_resp.results else "No match",
                "kw_rank": f"{kw_resp.results[0].rank:.4f}" if kw_resp.results and kw_resp.results[0].rank is not None else "—",
                "sem_hits": len(sem_hits),
                "sem_latency_ms": sem_latency_ms,
                "sem_top": sem_hits[0].content if sem_hits else "No match",
                "sem_sim": f"{sem_hits[0].similarity:.4f}" if sem_hits else "—",
            }
        )

    avg_kw_ms = round(sum(r["kw_latency_ms"] for r in rows) / len(rows), 1)
    avg_sem_ms = round(sum(r["sem_latency_ms"] for r in rows) / len(rows), 1)
    total_kw_hits = sum(r["kw_hits"] for r in rows)
    total_sem_hits = sum(r["sem_hits"] for r in rows)

    lines = [
        "# Keyword (`tsquery`) vs. Semantic (`pgvector`) Search Comparison",
        "",
        "Automated benchmark across **10 test queries** comparing PostgreSQL `plainto_tsquery` (`GET /search`) and Gemini + Neon `pgvector` (`POST /search/semantic`).",
        "",
        "## Summary Metrics",
        "",
        "| Metric | Keyword Search (`tsquery`) | Semantic Search (`pgvector`) |",
        "| :--- | :---: | :---: |",
        f"| **Total Queries** | {len(rows)} | {len(rows)} |",
        f"| **Total Hits Returned (limit=3)** | {total_kw_hits} | {total_sem_hits} |",
        f"| **Average Latency (ms)** | {avg_kw_ms} ms | {avg_sem_ms} ms |",
        "",
        "## Side-by-Side Comparison",
        "",
        "| # | Type | Query | Keyword Hits | Keyword Latency | Semantic Hits | Top Similarity | Semantic Latency |",
        "| :-: | :--- | :--- | :---: | :---: | :---: | :---: | :---: |",
    ]

    for r in rows:
        lines.append(
            f"| {r['id']} | {r['label']} | {r['query']} | {r['kw_hits']} | {r['kw_latency_ms']} ms | {r['sem_hits']} | {r['sem_sim']} | {r['sem_latency_ms']} ms |"
        )

    lines.extend(["", "## Detailed Top Outputs", ""])
    for r in rows:
        lines.extend(
            [
                f"### {r['id']}. {r['label']}",
                f"- **Query:** `{r['query']}`",
                f"- **Keyword (`tsquery`):** {r['kw_hits']} hits | Latency: **{r['kw_latency_ms']} ms** | Top Rank: `{r['kw_rank']}`",
                f"  - Top Result: {r['kw_top']}",
                f"- **Semantic (`pgvector`):** {r['sem_hits']} hits | Latency: **{r['sem_latency_ms']} ms** | Top Similarity: `{r['sem_sim']}`",
                f"  - Top Result: {r['sem_top']}",
                "",
            ]
        )

    OUTPUT_DOC.write_text("\n".join(lines), encoding="utf-8")
    print(f"Comparison report written to: {OUTPUT_DOC}")


if __name__ == "__main__":
    asyncio.run(main())
