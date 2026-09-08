"""Embedding model benchmark for crime RAG.

Re-indexes the SAME document chunks with different embedding models,
runs the SAME retrieval pipeline (qe_hybrid), and compares quality.

Usage:
    python evaluation/run_embedding_benchmark.py
    python evaluation/run_embedding_benchmark.py --models all-MiniLM-L6-v2 all-mpnet-base-v2
    python evaluation/run_embedding_benchmark.py --skip-index   # reuse existing indices
"""

import asyncio
import json
import os
import sys
import time
import re
import argparse
import shutil
from pathlib import Path
from dataclasses import dataclass, field

sys.path.insert(0, str(Path(__file__).parent.parent))
from dotenv import load_dotenv
load_dotenv()

import numpy as np

from rag.vector_store.faiss_store import FaissVectorStore
from rag.retrieval.improved_retrieval_service import ImprovedRetrievalService
from backend.app.core.config import settings


# ---------------------------------------------------------------------------
# Embedding model registry
# ---------------------------------------------------------------------------

EMBEDDING_MODELS = {
    "all-MiniLM-L6-v2": {
        "name": "sentence-transformers/all-MiniLM-L6-v2",
        "dimension": 384,
        "description": "Current baseline. Fast, 384d, general-purpose.",
        "family": "general",
    },
    "all-mpnet-base-v2": {
        "name": "sentence-transformers/all-mpnet-base-v2",
        "dimension": 768,
        "description": "Strongest general-purpose ST model. 768d.",
        "family": "general",
    },
    "bge-base-en-v1.5": {
        "name": "BAAI/bge-base-en-v1.5",
        "dimension": 768,
        "description": "Retrieval-optimized. 768d. Needs query prefix.",
        "family": "retrieval",
        "query_prefix": "Represent this sentence for searching relevant passages: ",
    },
    "bge-small-en-v1.5": {
        "name": "BAAI/bge-small-en-v1.5",
        "dimension": 384,
        "description": "Compact retrieval model. 384d. Needs query prefix.",
        "family": "retrieval",
        "query_prefix": "Represent this sentence for searching relevant passages: ",
    },
}


# ---------------------------------------------------------------------------
# Helpers (same as other eval scripts)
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
# Index builder
# ---------------------------------------------------------------------------

async def build_index_for_model(
    model_key: str,
    model_info: dict,
    source_chunks: list[dict],
    index_dir: str,
) -> dict:
    """Re-embed all chunks with a given model and build FAISS index."""
    from sentence_transformers import SentenceTransformer
    import faiss

    print(f"\n  Loading model: {model_info['name']}...")
    st_model = SentenceTransformer(model_info["name"])
    actual_dim = st_model.get_sentence_embedding_dimension()
    print(f"  Model loaded. Dimension: {actual_dim}")

    # Embed all chunks
    texts = [c["content"] for c in source_chunks]
    print(f"  Embedding {len(texts)} chunks...")
    t0 = time.time()
    embeddings = st_model.encode(texts, convert_to_numpy=True, show_progress_bar=True, batch_size=64)
    embed_time = time.time() - t0
    print(f"  Embedding done in {embed_time:.1f}s")

    # Build FAISS index
    print(f"  Building FAISS index...")
    os.makedirs(index_dir, exist_ok=True)

    faiss_index = faiss.IndexFlatIP(actual_dim)
    embeddings_np = embeddings.astype(np.float32)
    faiss.normalize_L2(embeddings_np)
    faiss_index.add(embeddings_np)

    # Save
    faiss.write_index(faiss_index, os.path.join(index_dir, "index.faiss"))
    with open(os.path.join(index_dir, "chunks.json"), "w", encoding="utf-8") as f:
        json.dump(source_chunks, f, ensure_ascii=False, indent=2)

    index_size_bytes = (
        os.path.getsize(os.path.join(index_dir, "index.faiss"))
        + os.path.getsize(os.path.join(index_dir, "chunks.json"))
    )

    print(f"  Index saved: {faiss_index.ntotal} chunks, {index_size_bytes / 1024 / 1024:.1f} MB")

    return {
        "embed_time_s": embed_time,
        "dimension": actual_dim,
        "index_size_mb": index_size_bytes / 1024 / 1024,
        "chunk_count": faiss_index.ntotal,
    }


# ---------------------------------------------------------------------------
# Retrieval evaluator
# ---------------------------------------------------------------------------

async def evaluate_retrieval(
    model_key: str,
    model_info: dict,
    index_dir: str,
    eval_items: list[dict],
) -> dict:
    """Run qe_hybrid retrieval for a given model's index."""
    from sentence_transformers import SentenceTransformer

    # Load the embedding model for query encoding
    st_model = SentenceTransformer(model_info["name"])
    query_prefix = model_info.get("query_prefix", "")

    # Load FAISS store
    crime_store = FaissVectorStore(index_dir=index_dir)
    chunk_count = crime_store.chunk_count()

    # Build retrieval service with qe_hybrid settings
    all_chunks = crime_store._chunks if hasattr(crime_store, "_chunks") else []

    # We need a custom embedding service that uses this model
    class BenchmarkEmbedding:
        def __init__(self, model, prefix=""):
            self._model = model
            self._prefix = prefix
            self._dim = model.get_sentence_embedding_dimension()

        async def embed(self, texts):
            prefixed = [self._prefix + t for t in texts]
            return self._model.encode(prefixed, convert_to_numpy=True).tolist()

        async def embed_query(self, query):
            return (await self.embed([query]))[0]

        def dimension(self):
            return self._dim

    embedding_svc = BenchmarkEmbedding(st_model, query_prefix)

    retrieval_service = ImprovedRetrievalService(
        embedding_service=embedding_svc,
        vector_store=crime_store,
        all_chunks=all_chunks,
        use_query_expansion=True,
        use_hybrid=True,
        use_reranker=False,
        search_k=20,
    )

    # Evaluate
    results = []
    retrieval_times = []

    for i, item in enumerate(eval_items, 1):
        question = item["question"]
        expected_docs = item.get("expected_source_documents", [])

        t0 = time.time()
        try:
            ret_result = await retrieval_service.retrieve(query=question, top_k=5)
            chunks = ret_result.chunks
        except Exception as e:
            print(f"    [{i}] ERROR: {e}")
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
            "expected_source_documents": expected_docs,
            "retrieved_titles": retrieved_titles,
            "recall_at_1": r1,
            "recall_at_3": r3,
            "recall_at_5": r5,
            "mrr_value": mrr,
            "retrieval_time_ms": retrieval_ms,
        })

        status = "OK" if r1 else ("PARTIAL" if r3 else "FAIL")
        print(f"    [{i:2d}/{len(eval_items)}] R@1={r1}, R@3={r3}, R@5={r5}, MRR={mrr:.2f} [{status}] {question[:50]}...")

    n = len(results)
    avg_latency = sum(retrieval_times) / len(retrieval_times) if retrieval_times else 0

    metrics = {
        "model": model_key,
        "dimension": model_info["dimension"],
        "family": model_info["family"],
        "recall_at_1": sum(1 for r in results if r["recall_at_1"]) / n if n else 0,
        "recall_at_3": sum(1 for r in results if r["recall_at_3"]) / n if n else 0,
        "recall_at_5": sum(1 for r in results if r["recall_at_5"]) / n if n else 0,
        "mrr": sum(r["mrr_value"] for r in results) / n if n else 0,
        "avg_latency_ms": avg_latency,
        "chunk_count": chunk_count,
        "results": results,
    }

    return metrics


# ---------------------------------------------------------------------------
# Failure analysis
# ---------------------------------------------------------------------------

def analyze_failures(baseline_results: list[dict], best_results: list[dict]) -> list[dict]:
    """Classify each persistent failure into categories."""
    failures = []

    for i, (b, best) in enumerate(zip(baseline_results, best_results)):
        if not b["recall_at_1"]:
            expected = set(b["expected_source_documents"])
            retrieved_b = set(b["retrieved_titles"])
            retrieved_best = set(best["retrieved_titles"])

            # Classification logic
            overlap_b = expected & retrieved_b
            overlap_best = expected & retrieved_best

            if not overlap_b and not overlap_best:
                # No overlap in either baseline or best
                # Check if it's a content gap or terminology mismatch
                question_lower = b["question"].lower()
                if any(term in question_lower for term in [
                    "dying declaration", "station diary", "missing persons",
                    "disciplinary", "electronic evidence", "property recovered"
                ]):
                    category = "content_gap"
                    reason = "Document lacks specific section on this topic"
                elif any(term in question_lower for term in [
                    "sexual offences", "offences against the state"
                ]):
                    category = "embedding_issue"
                    reason = "BNS has 211 chunks; relevant content buried deep in large document"
                else:
                    category = "terminology_mismatch"
                    reason = "Query terms don't match document phrasing"
            elif overlap_b or overlap_best:
                # Found in results but not top-1
                category = "ranking_issue"
                reason = "Correct document in results but ranked below top-1"
            else:
                category = "evaluation_label_issue"
                reason = "Expected label may not match document naming convention"

            failures.append({
                "index": i,
                "question": b["question"][:80],
                "expected": list(expected),
                "baseline_retrieved": list(retrieved_b)[:3],
                "best_retrieved": list(retrieved_best)[:3],
                "category": category,
                "reason": reason,
            })

    return failures


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

async def main():
    parser = argparse.ArgumentParser(description="Embedding Model Benchmark")
    parser.add_argument(
        "--models",
        nargs="+",
        default=list(EMBEDDING_MODELS.keys()),
        help="Models to benchmark",
    )
    parser.add_argument("--skip-index", action="store_true", help="Reuse existing indices")
    parser.add_argument("--eval-data", default="evaluation/data/crime_case_qa.jsonl")
    parser.add_argument("--report-dir", default="evaluation/reports")
    args = parser.parse_args()

    # Load eval data
    eval_items = []
    with open(args.eval_data, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                item = json.loads(line)
                eval_items.append(item)

    print(f"Loaded {len(eval_items)} evaluation questions")

    # Load source chunks (same chunks for all models)
    source_chunks_path = os.path.join(settings.CRIME_INDEX_DIR, "chunks.json")
    with open(source_chunks_path, "r", encoding="utf-8") as f:
        source_chunks = json.load(f)
    print(f"Loaded {len(source_chunks)} source chunks from {settings.CRIME_INDEX_DIR}")

    # Run benchmark for each model
    all_metrics = []
    index_build_info = {}

    for model_key in args.models:
        if model_key not in EMBEDDING_MODELS:
            print(f"\nUnknown model: {model_key}, skipping")
            continue

        model_info = EMBEDDING_MODELS[model_key]
        index_dir = f"./embedding_benchmark/{model_key}"

        print(f"\n{'='*70}")
        print(f"  MODEL: {model_key}")
        print(f"  {model_info['description']}")
        print(f"{'='*70}")

        # Build index
        if not args.skip_index or not os.path.exists(os.path.join(index_dir, "index.faiss")):
            build_info = await build_index_for_model(model_key, model_info, source_chunks, index_dir)
            index_build_info[model_key] = build_info
        else:
            print(f"\n  Skipping index build (using existing)")
            index_build_info[model_key] = {
                "embed_time_s": 0,
                "dimension": model_info["dimension"],
                "index_size_mb": os.path.getsize(os.path.join(index_dir, "index.faiss")) / 1024 / 1024,
                "chunk_count": len(source_chunks),
            }

        # Evaluate retrieval
        print(f"\n  Evaluating retrieval quality...")
        metrics = await evaluate_retrieval(model_key, model_info, index_dir, eval_items)
        metrics["index_build"] = index_build_info[model_key]
        all_metrics.append(metrics)

        print(f"\n  RESULTS for {model_key}:")
        print(f"    Recall@1: {metrics['recall_at_1']:.1%}")
        print(f"    Recall@3: {metrics['recall_at_3']:.1%}")
        print(f"    Recall@5: {metrics['recall_at_5']:.1%}")
        print(f"    MRR:      {metrics['mrr']:.3f}")
        print(f"    Latency:  {metrics['avg_latency_ms']:.0f}ms")
        print(f"    Dim:      {metrics['dimension']}")
        print(f"    Index:    {index_build_info[model_key]['index_size_mb']:.1f} MB")

    # Generate comparison table
    print(f"\n\n{'='*70}")
    print(f"  EMBEDDING MODEL COMPARISON")
    print(f"{'='*70}")

    baseline = next((m for m in all_metrics if m["model"] == "all-MiniLM-L6-v2"), all_metrics[0])

    header = f"| {'Model':<25} | {'Dim':>4} | {'R@1':>6} | {'R@3':>6} | {'R@5':>6} | {'MRR':>6} | {'Latency':>8} | {'Index':>8} |"
    sep = f"|{'-'*27}|{'-'*6}|{'-'*8}|{'-'*8}|{'-'*8}|{'-'*8}|{'-'*10}|{'-'*10}|"
    print(header)
    print(sep)

    for m in all_metrics:
        r1_d = m["recall_at_1"] - baseline["recall_at_1"]
        r3_d = m["recall_at_3"] - baseline["recall_at_3"]
        r5_d = m["recall_at_5"] - baseline["recall_at_5"]
        mrr_d = m["mrr"] - baseline["mrr"]
        r1_s = f"{m['recall_at_1']:.1%}{'+' if r1_d>=0 else ''}{r1_d:.1%}" if m["model"] != baseline["model"] else f"{m['recall_at_1']:.1%}"
        r3_s = f"{m['recall_at_3']:.1%}{'+' if r3_d>=0 else ''}{r3_d:.1%}" if m["model"] != baseline["model"] else f"{m['recall_at_3']:.1%}"
        r5_s = f"{m['recall_at_5']:.1%}{'+' if r5_d>=0 else ''}{r5_d:.1%}" if m["model"] != baseline["model"] else f"{m['recall_at_5']:.1%}"
        mrr_s = f"{m['mrr']:.3f}{'+' if mrr_d>=0 else ''}{mrr_d:.3f}" if m["model"] != baseline["model"] else f"{m['mrr']:.3f}"
        idx_mb = m["index_build"]["index_size_mb"]
        print(f"| {m['model']:<25} | {m['dimension']:>4} | {r1_s:>6} | {r3_s:>6} | {r5_s:>6} | {mrr_s:>6} | {m['avg_latency_ms']:>6.0f}ms | {idx_mb:>6.1f}MB |")

    # Failure analysis
    print(f"\n\n{'='*70}")
    print(f"  FAILURE ANALYSIS")
    print(f"{'='*70}")

    best = max(all_metrics, key=lambda m: m["mrr"])
    failures = analyze_failures(baseline["results"], best["results"])

    category_counts = {}
    for f in failures:
        cat = f["category"]
        category_counts[cat] = category_counts.get(cat, 0) + 1

    print(f"\n  Failure categories:")
    for cat, count in sorted(category_counts.items(), key=lambda x: -x[1]):
        print(f"    {cat}: {count}")

    # Save report
    os.makedirs(args.report_dir, exist_ok=True)

    report = {
        "date": time.strftime("%Y-%m-%d %H:%M:%S"),
        "dataset": args.eval_data,
        "total_questions": len(eval_items),
        "models_evaluated": len(all_metrics),
        "source_chunks": len(source_chunks),
        "results": [
            {
                "model": m["model"],
                "dimension": m["dimension"],
                "family": m["family"],
                "recall_at_1": m["recall_at_1"],
                "recall_at_3": m["recall_at_3"],
                "recall_at_5": m["recall_at_5"],
                "mrr": m["mrr"],
                "avg_latency_ms": m["avg_latency_ms"],
                "index_size_mb": m["index_build"]["index_size_mb"],
                "embed_time_s": m["index_build"]["embed_time_s"],
            }
            for m in all_metrics
        ],
        "baseline_model": baseline["model"],
        "best_model": best["model"],
        "failures": failures,
        "failure_categories": category_counts,
    }

    report_path = os.path.join(args.report_dir, "embedding_benchmark.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    # Write markdown report
    md_path = os.path.join(args.report_dir, "embedding_benchmark.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(f"# Embedding Model Benchmark Report\n\n")
        f.write(f"**Date:** {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"**Dataset:** {len(eval_items)} questions, {len(source_chunks)} source chunks\n\n")
        f.write(f"## Results\n\n")
        f.write(f"| Model | Dim | R@1 | R@3 | R@5 | MRR | Latency | Index Size |\n")
        f.write(f"|-------|-----|-----|-----|-----|-----|---------|------------|\n")
        for m in all_metrics:
            r1_d = m["recall_at_1"] - baseline["recall_at_1"]
            r3_d = m["recall_at_3"] - baseline["recall_at_3"]
            r5_d = m["recall_at_5"] - baseline["recall_at_5"]
            mrr_d = m["mrr"] - baseline["mrr"]
            r1_sign = "+" if r1_d >= 0 else ""
            r3_sign = "+" if r3_d >= 0 else ""
            r5_sign = "+" if r5_d >= 0 else ""
            mrr_sign = "+" if mrr_d >= 0 else ""
            idx_mb = m["index_build"]["index_size_mb"]
            f.write(f"| **{m['model']}** | {m['dimension']} | ")
            f.write(f"{m['recall_at_1']:.1%} ({r1_sign}{r1_d:.1%}) | ")
            f.write(f"{m['recall_at_3']:.1%} ({r3_sign}{r3_d:.1%}) | ")
            f.write(f"{m['recall_at_5']:.1%} ({r5_sign}{r5_d:.1%}) | ")
            f.write(f"{m['mrr']:.3f} ({mrr_sign}{mrr_d:.3f}) | ")
            f.write(f"{m['avg_latency_ms']:.0f}ms | {idx_mb:.1f}MB |\n")

        f.write(f"\n## Failure Analysis\n\n")
        for cat, count in sorted(category_counts.items(), key=lambda x: -x[1]):
            f.write(f"- **{cat}**: {count} cases\n")

    print(f"\n  Reports saved:")
    print(f"    {report_path}")
    print(f"    {md_path}")


if __name__ == "__main__":
    asyncio.run(main())
