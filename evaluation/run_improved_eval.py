"""Improved retrieval evaluation runner.

Tests multiple configurations against the same 36-question dataset.
Produces comparison table and error analysis.

Usage:
    python evaluation/run_improved_eval.py --config baseline
    python evaluation/run_improved_eval.py --config chunking
    python evaluation/run_improved_eval.py --config query_expansion
    python evaluation/run_improved_eval.py --config hybrid
    python evaluation/run_improved_eval.py --config reranking
    python evaluation/run_improved_eval.py --config combined
    python evaluation/run_improved_eval.py --config all
"""

import asyncio
import json
import os
import sys
import time
import re
import argparse
from pathlib import Path
from dataclasses import dataclass, field, asdict
from typing import Optional

sys.path.insert(0, str(Path(__file__).parent.parent))
from dotenv import load_dotenv
load_dotenv()

from rag.embeddings.embedding_service import SentenceTransformerEmbedding
from rag.vector_store.faiss_store import FaissVectorStore
from rag.retrieval.retrieval_service import RetrievalService
from rag.retrieval.improved_retrieval_service import ImprovedRetrievalService
from rag.chunking.semantic_chunker import load_and_chunk_documents
from backend.app.core.config import settings


# ---------------------------------------------------------------------------
# Helpers (same as baseline eval)
# ---------------------------------------------------------------------------

def _normalize_title(title: str) -> str:
    t = title.lower().strip()
    t = re.sub(r"[^a-z0-9\s]", "", t)
    t = re.sub(r"\s+", " ", t)
    return t


def _title_matches_any(retrieved_title: str, expected_titles: list[str]) -> bool:
    norm_retrieved = _normalize_title(retrieved_title)
    for expected in expected_titles:
        norm_expected = _normalize_title(expected)
        if norm_expected in norm_retrieved or norm_retrieved in norm_expected:
            return True
        words_r = set(norm_retrieved.split())
        words_e = set(norm_expected.split())
        if len(words_e) > 0 and len(words_e & words_r) / len(words_e) >= 0.6:
            return True
    return False


def _compute_recall_at_k(retrieved_titles, expected_titles, k):
    if not expected_titles:
        return True
    return any(_title_matches_any(t, expected_titles) for t in retrieved_titles[:k])


def _compute_mrr(retrieved_titles, expected_titles):
    if not expected_titles:
        return 1.0
    for i, title in enumerate(retrieved_titles, 1):
        if _title_matches_any(title, expected_titles):
            return 1.0 / i
    return 0.0


# ---------------------------------------------------------------------------
# Configurations
# ---------------------------------------------------------------------------

@dataclass
class EvalConfig:
    name: str
    description: str
    use_query_expansion: bool = False
    use_hybrid: bool = False
    use_reranker: bool = False
    use_semantic_chunking: bool = False
    faiss_weight: float = 0.6
    bm25_weight: float = 0.4
    index_dir: str = ""
    search_k: int = 20


CONFIGS = {
    "baseline": EvalConfig(
        name="baseline",
        description="Original FAISS dense retrieval, no improvements",
        index_dir=settings.CRIME_INDEX_DIR,
    ),
    "semantic": EvalConfig(
        name="semantic",
        description="Section-aware semantic chunking only (433 chunks)",
        use_semantic_chunking=True,
        index_dir="./crime_demo_index_v2",
    ),
    "semantic_qe": EvalConfig(
        name="semantic_qe",
        description="Semantic chunking + query expansion",
        use_semantic_chunking=True,
        use_query_expansion=True,
        index_dir="./crime_demo_index_v2",
    ),
    "semantic_qe_hybrid": EvalConfig(
        name="semantic_qe_hybrid",
        description="Semantic chunking + query expansion + hybrid (0.85/0.15)",
        use_semantic_chunking=True,
        use_query_expansion=True,
        use_hybrid=True,
        faiss_weight=0.85,
        bm25_weight=0.15,
        index_dir="./crime_demo_index_v2",
    ),
    "chunking": EvalConfig(
        name="chunking",
        description="Section-aware semantic chunking (alias for semantic)",
        use_semantic_chunking=True,
        index_dir="./crime_demo_index_v2",
    ),
    "query_expansion": EvalConfig(
        name="query_expansion",
        description="Query preprocessing with legal terminology expansion",
        use_query_expansion=True,
        index_dir=settings.CRIME_INDEX_DIR,
    ),
    "hybrid": EvalConfig(
        name="hybrid",
        description="FAISS + BM25 reciprocal rank fusion",
        use_hybrid=True,
        index_dir=settings.CRIME_INDEX_DIR,
    ),
    "reranking": EvalConfig(
        name="reranking",
        description="Dense retrieval + cross-encoder reranking",
        use_reranker=True,
        index_dir=settings.CRIME_INDEX_DIR,
    ),
    "combined": EvalConfig(
        name="combined",
        description="Query expansion + hybrid (0.85/0.15) + reranking",
        use_query_expansion=True,
        use_hybrid=True,
        use_reranker=True,
        faiss_weight=0.85,
        bm25_weight=0.15,
        index_dir=settings.CRIME_INDEX_DIR,
    ),
    "hybrid_tuned": EvalConfig(
        name="hybrid_tuned",
        description="Hybrid with high FAISS weight (0.85/0.15)",
        use_hybrid=True,
        faiss_weight=0.85,
        bm25_weight=0.15,
        index_dir=settings.CRIME_INDEX_DIR,
    ),
    "qe_hybrid": EvalConfig(
        name="qe_hybrid",
        description="Query expansion + hybrid (0.85/0.15)",
        use_query_expansion=True,
        use_hybrid=True,
        faiss_weight=0.85,
        bm25_weight=0.15,
        index_dir=settings.CRIME_INDEX_DIR,
    ),
}


# ---------------------------------------------------------------------------
# Main evaluation
# ---------------------------------------------------------------------------

async def run_eval_for_config(config: EvalConfig, eval_items: list[dict]) -> dict:
    """Run evaluation for a single configuration."""
    print(f"\n{'='*70}")
    print(f"  CONFIG: {config.name} — {config.description}")
    print(f"{'='*70}")

    # Initialize services
    embedding_service = SentenceTransformerEmbedding()

    # Check if semantic chunking index exists
    index_dir = config.index_dir
    if config.use_semantic_chunking and not os.path.exists(os.path.join(index_dir, "index.faiss")):
        print(f"\n  Building semantic chunking index...")
        await _build_semantic_index(index_dir)

    crime_store = FaissVectorStore(index_dir=index_dir)
    chunk_count = crime_store.chunk_count()
    print(f"  Index: {index_dir} ({chunk_count} chunks)")

    # Build retrieval service
    if config.use_hybrid or config.use_reranker or config.use_query_expansion:
        # Need all chunks for BM25 index
        all_chunks = crime_store._chunks if hasattr(crime_store, "_chunks") else []
        retrieval_service = ImprovedRetrievalService(
            embedding_service=embedding_service,
            vector_store=crime_store,
            all_chunks=all_chunks,
            use_query_expansion=config.use_query_expansion,
            use_hybrid=config.use_hybrid,
            use_reranker=config.use_reranker,
            search_k=config.search_k,
        )
    else:
        retrieval_service = RetrievalService(
            embedding_service=embedding_service,
            vector_store=crime_store,
        )

    # Run evaluation
    results = []
    retrieval_times = []

    for i, item in enumerate(eval_items, 1):
        question = item["question"]
        expected_docs = item.get("expected_source_documents", [])
        q_type = item.get("question_type", "answerable")

        t0 = time.time()
        try:
            if isinstance(retrieval_service, ImprovedRetrievalService):
                ret_result = await retrieval_service.retrieve(query=question, top_k=5)
                chunks = ret_result.chunks
            else:
                ret_result = await retrieval_service.retrieve(query=question, top_k=5)
                chunks = ret_result.chunks
            retrieval_ms = (time.time() - t0) * 1000
        except Exception as e:
            print(f"  [{i}] FAILED: {e}")
            chunks = []
            retrieval_ms = (time.time() - t0) * 1000

        retrieval_times.append(retrieval_ms)
        retrieved_titles = [c.get("title", "Unknown") for c in chunks]

        r1 = _compute_recall_at_k(retrieved_titles, expected_docs, 1)
        r3 = _compute_recall_at_k(retrieved_titles, expected_docs, 3)
        r5 = _compute_recall_at_k(retrieved_titles, expected_docs, 5)
        mrr = _compute_mrr(retrieved_titles, expected_docs)

        results.append({
            "question": question,
            "question_type": q_type,
            "expected_source_documents": expected_docs,
            "retrieved_titles": retrieved_titles,
            "recall_at_1": r1,
            "recall_at_3": r3,
            "recall_at_5": r5,
            "mrr_value": mrr,
            "retrieval_time_ms": retrieval_ms,
        })

        status = "OK" if r1 else ("PARTIAL" if r3 else "FAIL")
        print(f"  [{i:2d}/{len(eval_items)}] R@1={r1}, R@3={r3}, R@5={r5}, MRR={mrr:.2f} [{status}] {question[:55]}...")

    # Compute metrics
    n = len(results)
    metrics = {
        "config": config.name,
        "description": config.description,
        "recall_at_1": sum(1 for r in results if r["recall_at_1"]) / n if n else 0,
        "recall_at_3": sum(1 for r in results if r["recall_at_3"]) / n if n else 0,
        "recall_at_5": sum(1 for r in results if r["recall_at_5"]) / n if n else 0,
        "mrr": sum(r["mrr_value"] for r in results) / n if n else 0,
        "avg_retrieval_time_ms": sum(retrieval_times) / len(retrieval_times) if retrieval_times else 0,
        "total_questions": n,
        "index_chunks": chunk_count,
        "results": results,
    }

    print(f"\n  RESULTS for {config.name}:")
    print(f"    Recall@1: {metrics['recall_at_1']:.1%}")
    print(f"    Recall@3: {metrics['recall_at_3']:.1%}")
    print(f"    Recall@5: {metrics['recall_at_5']:.1%}")
    print(f"    MRR:      {metrics['mrr']:.3f}")
    print(f"    Avg time: {metrics['avg_retrieval_time_ms']:.0f}ms")

    return metrics


async def _build_semantic_index(index_dir: str):
    """Build FAISS index using semantic chunking."""
    from rag.embeddings.embedding_service import SentenceTransformerEmbedding
    from rag.vector_store.faiss_store import FaissVectorStore
    import uuid

    print("  Loading documents with section-aware chunking...")
    chunks = load_and_chunk_documents(
        data_dir=settings.CRIME_DOCS_DIR,
        max_words=400,
        min_words=80,
    )
    print(f"  Created {len(chunks)} chunks from semantic chunking")

    print("  Generating embeddings...")
    embedding_service = SentenceTransformerEmbedding()
    texts = [c["content"] for c in chunks]
    embeddings = await embedding_service.embed(texts)

    for chunk, emb in zip(chunks, embeddings):
        chunk["embedding"] = emb

    print("  Building FAISS index...")
    store = FaissVectorStore(index_dir=index_dir)
    await store.add(chunks)
    print(f"  Semantic index built: {len(chunks)} chunks at {index_dir}")


def generate_comparison_table(all_metrics: list[dict], baseline_metrics: dict) -> str:
    """Generate markdown comparison table."""
    md = "## Retrieval Configuration Comparison\n\n"
    md += "| Config | Recall@1 | Recall@3 | Recall@5 | MRR | Avg Time | Chunks |\n"
    md += "|--------|----------|----------|----------|-----|----------|--------|\n"

    for m in all_metrics:
        r1_delta = m["recall_at_1"] - baseline_metrics["recall_at_1"]
        r3_delta = m["recall_at_3"] - baseline_metrics["recall_at_3"]
        r5_delta = m["recall_at_5"] - baseline_metrics["recall_at_5"]
        mrr_delta = m["mrr"] - baseline_metrics["mrr"]

        r1_str = f"{m['recall_at_1']:.1%} ({r1_delta:+.1%})"
        r3_str = f"{m['recall_at_3']:.1%} ({r3_delta:+.1%})"
        r5_str = f"{m['recall_at_5']:.1%} ({r5_delta:+.1%})"
        mrr_str = f"{m['mrr']:.3f} ({mrr_delta:+.3f})"

        md += f"| **{m['config']}** | {r1_str} | {r3_str} | {r5_str} | {mrr_str} | {mrr_str} | {m['avg_retrieval_time_ms']:.0f}ms | {m['index_chunks']} |\n"

    return md


def generate_error_analysis(baseline_results: list[dict], best_results: list[dict]) -> str:
    """Generate error analysis for failed retrieval cases."""
    md = "## Error Analysis — Failed Retrieval Cases\n\n"

    # Find cases that failed in baseline
    failed_baseline = [
        r for r in baseline_results
        if r["question_type"] == "answerable" and not r["recall_at_1"]
    ]

    for i, r in enumerate(failed_baseline[:12], 1):
        question = r["question"]
        expected = r["expected_source_documents"]
        retrieved = r["retrieved_titles"]

        # Find same question in best config
        best_match = None
        for br in best_results:
            if br["question"] == question:
                best_match = br
                break

        best_r1 = best_match["recall_at_1"] if best_match else "N/A"
        best_r3 = best_match["recall_at_3"] if best_match else "N/A"
        best_retrieved = best_match["retrieved_titles"] if best_match else []

        md += f"### Case {i}: {question[:80]}...\n\n"
        md += f"- **Expected:** {expected}\n"
        md += f"- **Baseline retrieved:** {retrieved[:3]}\n"
        md += f"- **Baseline R@1:** {r['recall_at_1']}, R@3: {r['recall_at_3']}\n"
        md += f"- **Best config R@1:** {best_r1}, R@3: {best_r3}\n"
        md += f"- **Best config retrieved:** {best_retrieved[:3]}\n"

        # Diagnosis
        expected_norm = [_normalize_title(e) for e in expected]
        retrieved_norm = [_normalize_title(rt) for rt in retrieved]
        overlap = set(expected_norm) & set(retrieved_norm)

        if not overlap:
            md += "- **Diagnosis:** No overlap between expected and retrieved documents. "
            if any("bns" in e.lower() for e in expected):
                md += "BNS content may be fragmented across many chunks, making keyword matching difficult.\n"
            elif any("bnss" in e.lower() for e in expected):
                md += "BNSS guidelines may not have strong semantic match with query terms.\n"
            elif any("sho" in e.lower() for e in expected):
                md += "SHO booklet content may have different terminology than query.\n"
            elif any("sop" in e.lower() for e in expected):
                md += "SOP document may use different section names than query terms.\n"
            else:
                md += "Retrieval may need better semantic understanding of the query.\n"
        else:
            md += "- **Diagnosis:** Expected document IS in results but not in top-1. Ranking needs improvement.\n"

        md += "\n"

    return md


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Improved Retrieval Evaluation")
    parser.add_argument(
        "--config",
        choices=list(CONFIGS.keys()) + ["all"],
        default="baseline",
        help="Configuration to evaluate",
    )
    parser.add_argument("--eval-data", default="evaluation/data/crime_case_qa.jsonl")
    parser.add_argument("--report-dir", default="evaluation/reports")
    args = parser.parse_args()

    # Load eval data
    eval_items = []
    with open(args.eval_data, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                eval_items.append(json.loads(line))

    if args.config == "all":
        configs_to_run = list(CONFIGS.values())
    else:
        configs_to_run = [CONFIGS[args.config]]

    # Run evaluations
    all_metrics = []
    for config in configs_to_run:
        metrics = asyncio.run(run_eval_for_config(config, eval_items))
        all_metrics.append(metrics)

    # Save results
    os.makedirs(args.report_dir, exist_ok=True)

    # Find baseline for comparison
    baseline = all_metrics[0] if all_metrics[0]["config"] == "baseline" else None
    if not baseline:
        # Run baseline separately
        baseline = asyncio.run(run_eval_for_config(CONFIGS["baseline"], eval_items))

    # Generate comparison table
    comparison_md = generate_comparison_table(all_metrics, baseline)
    error_analysis_md = generate_error_analysis(
        baseline["results"],
        all_metrics[-1]["results"] if len(all_metrics) > 1 else baseline["results"],
    )

    # Write comparison report
    report_path = os.path.join(args.report_dir, "retrieval_comparison.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(f"# Retrieval Improvement Comparison Report\n\n")
        f.write(f"**Date:** {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write(comparison_md)
        f.write("\n")
        f.write(error_analysis_md)

    # Write JSON
    json_path = os.path.join(args.report_dir, "retrieval_comparison.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(all_metrics, f, indent=2, ensure_ascii=False, default=str)

    print(f"\n{'='*70}")
    print(f"  COMPARISON TABLE")
    print(f"{'='*70}")
    print(comparison_md)
    print(f"\n  Reports saved to: {report_path}")
    print(f"  JSON saved to: {json_path}")
