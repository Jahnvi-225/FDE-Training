"""Chunking experiment script: chunks Policy PDFs in Neon and compares keyword vs. semantic search."""

import argparse
import asyncio
from pathlib import Path
import sys
import time

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

import psycopg
from pypdf import PdfReader

from src.core.config import DATABASE_URL
from src.services.chunking_service import EXPERIMENT_CONFIGS, chunk_text
from src.services.document_service import DocumentService
from src.services.search_service import SearchService

POLICY_DIR = Path(__file__).resolve().parent.parent / "Policy"
OUTPUT_DOC = Path(__file__).resolve().parent.parent / "docs" / "chunking_experiment_results.md"

EVAL_QUERIES: list[dict[str, str]] = [
    {"id": "1", "label": "Appraisal Eligibility", "query": "Who is eligible for the annual performance appraisal and review cycle?"},
    {"id": "2", "label": "Leave of Absence", "query": "How many days of paid leave or leave of absence are employees entitled to?"},
    {"id": "3", "label": "WFH Approval", "query": "What is the process to request and get approval for work from home?"},
    {"id": "4", "label": "Appraisal Rating", "query": "How are performance ratings or appraisal scores evaluated?"},
    {"id": "5", "label": "Remote Work Equipment", "query": "What are the expectations and guidelines during work from home hours?"},
]


def load_policy_documents() -> list[dict]:
    """Extract text from all PDF files in the Policy/ folder."""
    if not POLICY_DIR.exists():
        raise FileNotFoundError(f"Policy directory not found: {POLICY_DIR}")

    docs: list[dict] = []
    for pdf_path in sorted(POLICY_DIR.glob("*.pdf")):
        reader = PdfReader(str(pdf_path))
        pages_text = [page.extract_text() or "" for page in reader.pages]
        full_text = "\n".join(pages_text).replace("\x00", "").strip()
        if full_text:
            docs.append(
                {
                    "content": full_text,
                    "metadata": {
                        "source": pdf_path.name,
                        "category": pdf_path.stem.lower(),
                        "pages": len(reader.pages),
                    },
                }
            )
    return docs


async def reset_documents_table() -> None:
    """Clear existing chunks in Neon before inserting a new chunking configuration."""
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is not configured in .env")
    async with await psycopg.AsyncConnection.connect(DATABASE_URL, autocommit=True) as conn:
        await conn.execute("TRUNCATE TABLE documents RESTART IDENTITY;")


async def run_experiment_for_config(
    document_service: DocumentService,
    policy_docs: list[dict],
    chunk_size: int,
    chunk_overlap: int,
) -> dict:
    """Renew chunks in Neon for (chunk_size, chunk_overlap) and evaluate 5 policy queries."""
    print(f"\n=== Running config: chunk_size={chunk_size}, chunk_overlap={chunk_overlap} ===")
    await reset_documents_table()

    total_chunks = 0
    for doc in policy_docs:
        chunks = chunk_text(doc["content"], chunk_size=chunk_size, chunk_overlap=chunk_overlap)
        for ch in chunks:
            meta = {
                **doc["metadata"],
                "chunk_index": ch.chunk_index,
                "token_count": ch.token_count,
                "chunk_size": chunk_size,
                "chunk_overlap": chunk_overlap,
            }
            await document_service.insert_document(content=ch.content, metadata=meta)
            total_chunks += 1

    print(f"Inserted {total_chunks} policy chunks into Neon.")

    query_results: list[dict] = []
    for item in EVAL_QUERIES:
        q = item["query"]

        t0 = time.perf_counter()
        kw_resp = await SearchService.search_by_keyword(q, limit=3)
        kw_ms = round((time.perf_counter() - t0) * 1000, 1)

        t1 = time.perf_counter()
        sem_hits = await document_service.semantic_search(q, limit=3)
        sem_ms = round((time.perf_counter() - t1) * 1000, 1)

        query_results.append(
            {
                "id": item["id"],
                "label": item["label"],
                "query": q,
                "kw_hits": kw_resp.total_results,
                "kw_ms": kw_ms,
                "kw_source": kw_resp.results[0].metadata.get("source", "—") if kw_resp.results else "—",
                "kw_top": kw_resp.results[0].content[:180].replace("\n", " ") if kw_resp.results else "No match",
                "sem_hits": len(sem_hits),
                "sem_ms": sem_ms,
                "sem_sim": f"{sem_hits[0].similarity:.4f}" if sem_hits else "—",
                "sem_source": sem_hits[0].metadata.get("source", "—") if sem_hits else "—",
                "sem_top": sem_hits[0].content[:180].replace("\n", " ") if sem_hits else "No match",
            }
        )

    return {
        "chunk_size": chunk_size,
        "chunk_overlap": chunk_overlap,
        "total_chunks": total_chunks,
        "results": query_results,
    }


def write_report(experiments: list[dict]) -> None:
    lines = [
        "# Policy Chunking Experiment Results (Keyword vs. Semantic Search)",
        "",
        "Compares 5 policy queries across chunking configurations (`chunk_size`, `chunk_overlap`) on `Policy/` PDFs stored in Neon PostgreSQL.",
        "",
    ]

    for exp in experiments:
        lines.extend(
            [
                f"## Config: `chunk_size={exp['chunk_size']}`, `chunk_overlap={exp['chunk_overlap']}` ({exp['total_chunks']} chunks)",
                "",
                "| # | Type | Query | KW Hits | KW Source | KW Latency | Sem Hits | Top Sim | Sem Source | Sem Latency |",
                "| :-: | :--- | :--- | :---: | :--- | :---: | :---: | :---: | :--- | :---: |",
            ]
        )
        for r in exp["results"]:
            lines.append(
                f"| {r['id']} | {r['label']} | {r['query']} | {r['kw_hits']} | {r['kw_source']} | {r['kw_ms']} ms | {r['sem_hits']} | {r['sem_sim']} | {r['sem_source']} | {r['sem_ms']} ms |"
            )
        lines.append("")

    OUTPUT_DOC.write_text("\n".join(lines), encoding="utf-8")
    print(f"\nExperiment report written to: {OUTPUT_DOC}")


async def main() -> None:
    parser = argparse.ArgumentParser(description="Run Policy PDF chunking experiments on Neon.")
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Prompt for a single custom chunk_size and chunk_overlap instead of running all EXPERIMENT_CONFIGS.",
    )
    args = parser.parse_args()

    policy_docs = load_policy_documents()
    print(f"Loaded {len(policy_docs)} policy PDFs from {POLICY_DIR}")

    if args.interactive:
        chunk_size = int(input("Enter chunk_size (e.g. 300): ").strip())
        chunk_overlap = int(input("Enter chunk_overlap (e.g. 50): ").strip())
        configs = [{"chunk_size": chunk_size, "chunk_overlap": chunk_overlap}]
    else:
        configs = EXPERIMENT_CONFIGS

    document_service = DocumentService()
    experiments = []
    for cfg in configs:
        exp = await run_experiment_for_config(
            document_service,
            policy_docs=policy_docs,
            chunk_size=cfg["chunk_size"],
            chunk_overlap=cfg["chunk_overlap"],
        )
        experiments.append(exp)

    write_report(experiments)


if __name__ == "__main__":
    asyncio.run(main())
