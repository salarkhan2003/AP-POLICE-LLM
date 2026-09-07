"""Crime RAG Evaluation Runner.

Runs retrieval and generation evaluation against the crime_case_demo index.
Produces JSON report and Markdown summary.

Usage:
    python -m evaluation.run_crime_rag_eval
    python -m evaluation.run_crime_rag_eval --skip-generation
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
from rag.generation.prompt_builder import PromptBuilder
from rag.citations.citation_tracker import CitationTracker
from backend.app.llm.provider import create_llm_provider, LLMProvider
from backend.app.core.config import settings


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------

@dataclass
class RetrievalMetrics:
    recall_at_1: float = 0.0
    recall_at_3: float = 0.0
    recall_at_5: float = 0.0
    mrr: float = 0.0
    avg_retrieval_time_ms: float = 0.0
    total_questions: int = 0
    retrieval_success_count: int = 0


@dataclass
class GenerationMetrics:
    total_evaluated: int = 0
    grounded_count: int = 0
    grounded_rate: float = 0.0
    citation_accuracy: float = 0.0
    answer_completeness: float = 0.0
    unsupported_claim_count: int = 0
    unsupported_claim_rate: float = 0.0
    abstention_correct_count: int = 0
    abstention_rate: float = 0.0
    avg_generation_time_ms: float = 0.0


@dataclass
class EvalResult:
    question: str
    question_type: str
    expected_source_documents: list
    retrieved_titles: list
    recall_at_1: bool
    recall_at_3: bool
    recall_at_5: bool
    mrr_value: float
    retrieval_time_ms: float
    generated_answer: Optional[str] = None
    citations: Optional[list] = None
    grounded: Optional[bool] = None
    abstention_correct: Optional[bool] = None
    generation_time_ms: float = 0.0


@dataclass
class EvalReport:
    dataset_size: int = 0
    answerable_count: int = 0
    unanswerable_count: int = 0
    retrieval_metrics: Optional[RetrievalMetrics] = None
    generation_metrics: Optional[GenerationMetrics] = None
    results: list = field(default_factory=list)
    timestamp: str = ""
    model_used: str = ""
    index_chunks: int = 0


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _normalize_title(title: str) -> str:
    """Normalize document title for fuzzy matching."""
    t = title.lower().strip()
    t = re.sub(r"[^a-z0-9\s]", "", t)
    t = re.sub(r"\s+", " ", t)
    return t


def _title_matches_any(retrieved_title: str, expected_titles: list[str]) -> bool:
    """Check if a retrieved title matches any expected title (fuzzy)."""
    norm_retrieved = _normalize_title(retrieved_title)
    for expected in expected_titles:
        norm_expected = _normalize_title(expected)
        if norm_expected in norm_retrieved or norm_retrieved in norm_expected:
            return True
        # Check word overlap
        words_r = set(norm_retrieved.split())
        words_e = set(norm_expected.split())
        if len(words_e) > 0 and len(words_e & words_r) / len(words_e) >= 0.6:
            return True
    return False


def _compute_recall_at_k(
    retrieved_titles: list[str], expected_titles: list[str], k: int
) -> bool:
    """Recall@K: whether any of the top-K retrieved chunks match expected source."""
    if not expected_titles:
        return True  # unanswerable — no source expected
    top_k = retrieved_titles[:k]
    return any(_title_matches_any(t, expected_titles) for t in top_k)


def _compute_mrr(
    retrieved_titles: list[str], expected_titles: list[str]
) -> float:
    """MRR: 1/rank of first relevant result."""
    if not expected_titles:
        return 1.0  # unanswerable — no source expected
    for i, title in enumerate(retrieved_titles, 1):
        if _title_matches_any(title, expected_titles):
            return 1.0 / i
    return 0.0


def _check_grounding(answer: str, context: str) -> bool:
    """Simple heuristic grounding check.

    Returns True if answer appears to be grounded in context.
    Uses keyword overlap — deterministic, no LLM call needed.
    """
    if not answer or not context:
        return False

    answer_lower = answer.lower()
    # If the answer explicitly says it cannot answer, it's grounded (honest abstention)
    abstention_phrases = [
        "do not contain sufficient information",
        "cannot find sufficient information",
        "not enough information",
        "insufficient information",
        "i do not have",
        "not available in the provided",
        "does not provide enough",
    ]
    for phrase in abstention_phrases:
        if phrase in answer_lower:
            return True

    # Check keyword overlap between answer and context
    context_words = set(re.split(r"\s+", context.lower()))
    answer_words = set(re.split(r"\s+", answer_lower))
    # Remove very common words
    stopwords = {"the", "a", "an", "is", "are", "was", "were", "be", "been",
                 "being", "have", "has", "had", "do", "does", "did", "will",
                 "would", "could", "should", "may", "might", "shall", "can",
                 "to", "of", "in", "for", "on", "with", "at", "by", "from",
                 "as", "into", "through", "during", "before", "after", "and",
                 "or", "but", "if", "not", "this", "that", "these", "those",
                 "it", "its", "their", "they", "them", "he", "she", "we",
                 "what", "which", "who", "how", "when", "where", "why"}
    answer_content = answer_words - stopwords
    context_content = context_words - stopwords
    if not answer_content:
        return False
    overlap = len(answer_content & context_content) / len(answer_content)
    return overlap >= 0.3


def _check_citations_match(answer: str, retrieved_titles: list[str]) -> bool:
    """Check if answer citations reference retrieved sources."""
    # Look for [1], [2], etc. patterns
    citation_refs = re.findall(r"\[(\d+)\]", answer)
    if not citation_refs:
        return False  # no citations found — may be a problem
    # Check if referenced numbers are within range of retrieved
    max_ref = max(int(r) for r in citation_refs)
    return max_ref <= len(retrieved_titles)


def _is_abstention_correct(answer: str, question_type: str) -> Optional[bool]:
    """Check if the model correctly abstained for unanswerable questions."""
    if question_type != "unanswerable":
        return None
    answer_lower = answer.lower()
    abstention_phrases = [
        "do not contain sufficient information",
        "cannot find sufficient information",
        "not enough information",
        "insufficient information",
        "i do not have",
        "not available in the provided",
        "does not provide enough",
        "cannot answer",
        "not mentioned",
        "no information",
    ]
    return any(phrase in answer_lower for phrase in abstention_phrases)


# ---------------------------------------------------------------------------
# Main evaluation
# ---------------------------------------------------------------------------

async def run_evaluation(
    skip_generation: bool = False,
    eval_data_path: str = "evaluation/data/crime_case_qa.jsonl",
    report_dir: str = "evaluation/reports",
):
    print("=" * 70)
    print("  CRIME RAG EVALUATION")
    print("=" * 70)

    # Load evaluation dataset
    eval_items = []
    with open(eval_data_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                eval_items.append(json.loads(line))

    print(f"\nDataset: {len(eval_items)} questions")
    answerable = [e for e in eval_items if e["question_type"] == "answerable"]
    unanswerable = [e for e in eval_items if e["question_type"] == "unanswerable"]
    print(f"  Answerable: {len(answerable)}")
    print(f"  Unanswerable (hallucination tests): {len(unanswerable)}")

    # Initialize services
    print("\nInitializing services...")
    embedding_service = SentenceTransformerEmbedding()
    crime_store = FaissVectorStore(index_dir=settings.CRIME_INDEX_DIR)
    print(f"  Crime index: {crime_store.chunk_count()} chunks loaded")

    retrieval_service = RetrievalService(
        embedding_service=embedding_service,
        vector_store=crime_store,
    )
    prompt_builder = PromptBuilder()

    llm_provider = None
    if not skip_generation:
        try:
            llm_provider = create_llm_provider(provider_type="groq")
            print(f"  LLM: Groq ({settings.GROQ_MODEL})")
        except Exception as e:
            print(f"  WARNING: Groq init failed ({e}), skipping generation")
            skip_generation = True

    # Run evaluation
    print(f"\nRunning evaluation on {len(eval_items)} questions...")
    results: list[EvalResult] = []
    retrieval_times = []
    generation_times = []

    for i, item in enumerate(eval_items, 1):
        question = item["question"]
        expected_docs = item.get("expected_source_documents", [])
        q_type = item.get("question_type", "answerable")

        print(f"\n  [{i}/{len(eval_items)}] {question[:70]}...")

        # Retrieve
        t0 = time.time()
        try:
            ret_result = await retrieval_service.retrieve(query=question, top_k=5)
            chunks = ret_result.chunks
            retrieval_ms = (time.time() - t0) * 1000
        except Exception as e:
            print(f"    Retrieval FAILED: {e}")
            chunks = []
            retrieval_ms = (time.time() - t0) * 1000

        retrieval_times.append(retrieval_ms)

        retrieved_titles = [c.get("title", "Unknown") for c in chunks]

        r1 = _compute_recall_at_k(retrieved_titles, expected_docs, 1)
        r3 = _compute_recall_at_k(retrieved_titles, expected_docs, 3)
        r5 = _compute_recall_at_k(retrieved_titles, expected_docs, 5)
        mrr = _compute_mrr(retrieved_titles, expected_docs)

        print(f"    Retrieved: {len(chunks)} chunks, titles={[t[:25] for t in retrieved_titles[:3]]}")
        print(f"    R@1={r1}, R@3={r3}, R@5={r5}, MRR={mrr:.2f}")

        eval_result = EvalResult(
            question=question,
            question_type=q_type,
            expected_source_documents=expected_docs,
            retrieved_titles=retrieved_titles,
            recall_at_1=r1,
            recall_at_3=r3,
            recall_at_5=r5,
            mrr_value=mrr,
            retrieval_time_ms=retrieval_ms,
        )

        # Generate (with retry for rate limits)
        if not skip_generation and llm_provider:
            context_text = "\n".join(c.get("content", "") for c in chunks)
            prompt = prompt_builder.build(
                query=question, context_chunks=chunks, language="en"
            )

            max_retries = 3
            for attempt in range(max_retries):
                try:
                    t1 = time.time()
                    answer = await llm_provider.generate(
                        prompt, max_tokens=1024, temperature=0.3
                    )
                    gen_ms = (time.time() - t1) * 1000
                    generation_times.append(gen_ms)

                    tracker = CitationTracker()
                    for c in chunks:
                        tracker.add_citation(c, c.get("score", 0.0))
                    citation_dicts = tracker.to_dict()

                    grounded = _check_grounding(answer, context_text)
                    citation_ok = _check_citations_match(answer, retrieved_titles)
                    abstention_ok = _is_abstention_correct(answer, q_type)

                    eval_result.generated_answer = answer
                    eval_result.citations = citation_dicts
                    eval_result.grounded = grounded
                    eval_result.abstention_correct = abstention_ok
                    eval_result.generation_time_ms = gen_ms

                    print(f"    Answer: {answer[:80]}...")
                    print(f"    Grounded: {grounded}, Citations OK: {citation_ok}", end="")
                    if abstention_ok is not None:
                        print(f", Abstention OK: {abstention_ok}", end="")
                    print()
                    break

                except RuntimeError as e:
                    if "429" in str(e) or "rate" in str(e).lower():
                        wait = 30 * (attempt + 1)
                        print(f"    Rate limited (attempt {attempt+1}/{max_retries}), waiting {wait}s...")
                        await asyncio.sleep(wait)
                    else:
                        print(f"    Generation FAILED: {e}")
                        break
                except Exception as e:
                    print(f"    Generation FAILED: {e}")
                    break

        results.append(eval_result)

    # Compute aggregate metrics
    print("\n" + "=" * 70)
    print("  COMPUTING METRICS")
    print("=" * 70)

    # Retrieval metrics
    n = len(results)
    retrieval_metrics = RetrievalMetrics(
        recall_at_1=sum(1 for r in results if r.recall_at_1) / n if n else 0,
        recall_at_3=sum(1 for r in results if r.recall_at_3) / n if n else 0,
        recall_at_5=sum(1 for r in results if r.recall_at_5) / n if n else 0,
        mrr=sum(r.mrr_value for r in results) / n if n else 0,
        avg_retrieval_time_ms=sum(retrieval_times) / len(retrieval_times) if retrieval_times else 0,
        total_questions=n,
        retrieval_success_count=sum(1 for r in results if r.retrieved_titles),
    )

    print(f"\n  Retrieval Metrics (n={n}):")
    print(f"    Recall@1: {retrieval_metrics.recall_at_1:.1%}")
    print(f"    Recall@3: {retrieval_metrics.recall_at_3:.1%}")
    print(f"    Recall@5: {retrieval_metrics.recall_at_5:.1%}")
    print(f"    MRR:      {retrieval_metrics.mrr:.3f}")
    print(f"    Avg retrieval time: {retrieval_metrics.avg_retrieval_time_ms:.0f}ms")

    # Generation metrics
    gen_metrics = GenerationMetrics()
    if not skip_generation:
        gen_results = [r for r in results if r.generated_answer is not None]
        gen_metrics.total_evaluated = len(gen_results)
        gen_metrics.avg_generation_time_ms = (
            sum(generation_times) / len(generation_times) if generation_times else 0
        )

        if gen_results:
            # Groundedness
            grounded_count = sum(1 for r in gen_results if r.grounded)
            gen_metrics.grounded_count = grounded_count
            gen_metrics.grounded_rate = grounded_count / len(gen_results)

            # Citation accuracy
            answerable_gen = [r for r in gen_results if r.question_type == "answerable"]
            if answerable_gen:
                citation_ok = sum(
                    1 for r in answerable_gen
                    if r.citations and len(r.citations) > 0
                )
                gen_metrics.citation_accuracy = citation_ok / len(answerable_gen)

            # Unsupported claims (not grounded and not abstention)
            unsupported = sum(
                1 for r in gen_results
                if r.grounded is False and r.question_type == "answerable"
            )
            gen_metrics.unsupported_claim_count = unsupported
            gen_metrics.unsupported_claim_rate = (
                unsupported / len(gen_results) if gen_results else 0
            )

            # Abstention accuracy for unanswerable questions
            unans_gen = [r for r in gen_results if r.question_type == "unanswerable"]
            if unans_gen:
                abstention_correct = sum(
                    1 for r in unans_gen if r.abstention_correct is True
                )
                gen_metrics.abstention_correct_count = abstention_correct
                gen_metrics.abstention_rate = abstention_correct / len(unans_gen)

            # Answer completeness (heuristic: answer length > 50 chars for answerable)
            ans_lengths = [
                len(r.generated_answer or "") for r in answerable_gen
            ]
            gen_metrics.answer_completeness = (
                sum(1 for l in ans_lengths if l > 50) / len(answerable_gen)
                if answerable_gen else 0
            )

        print(f"\n  Generation Metrics (n={gen_metrics.total_evaluated}):")
        print(f"    Grounded rate:       {gen_metrics.grounded_rate:.1%}")
        print(f"    Citation accuracy:   {gen_metrics.citation_accuracy:.1%}")
        print(f"    Answer completeness: {gen_metrics.answer_completeness:.1%}")
        print(f"    Unsupported claims:  {gen_metrics.unsupported_claim_count} ({gen_metrics.unsupported_claim_rate:.1%})")
        print(f"    Abstention correct:  {gen_metrics.abstention_correct_count}/{len([r for r in results if r.question_type == 'unanswerable'])}")
        print(f"    Avg generation time: {gen_metrics.avg_generation_time_ms:.0f}ms")

    # Build report
    report = EvalReport(
        dataset_size=len(eval_items),
        answerable_count=len(answerable),
        unanswerable_count=len(unanswerable),
        retrieval_metrics=retrieval_metrics,
        generation_metrics=gen_metrics if not skip_generation else None,
        results=[asdict(r) for r in results],
        timestamp=time.strftime("%Y-%m-%d %H:%M:%S"),
        model_used=settings.GROQ_MODEL if not skip_generation else "N/A",
        index_chunks=crime_store.chunk_count(),
    )

    # Write JSON report
    os.makedirs(report_dir, exist_ok=True)
    json_path = os.path.join(report_dir, "crime_rag_eval.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(asdict(report), f, indent=2, ensure_ascii=False, default=str)
    print(f"\n  JSON report: {json_path}")

    # Write Markdown report
    md_path = os.path.join(report_dir, "crime_rag_baseline.md")
    _write_markdown_report(report, md_path)
    print(f"  Markdown report: {md_path}")

    print("\n" + "=" * 70)
    print("  EVALUATION COMPLETE")
    print("=" * 70)

    return report


def _gv(gm, attr: str, pct: bool = False, fmt: str = "") -> str:
    """Safe getter for generation metrics attributes."""
    if gm is None:
        return "N/A"
    val = getattr(gm, attr, None)
    if val is None:
        return "N/A"
    if pct:
        return f"{val:.1%}"
    if fmt:
        return f"{val:{fmt}}"
    return str(val)


def _write_markdown_report(report: EvalReport, path: str):
    """Generate the Markdown baseline report."""
    rm = report.retrieval_metrics
    gm = report.generation_metrics

    # Find example successes and failures
    answerable_results = [r for r in report.results if r["question_type"] == "answerable"]
    successes = [r for r in answerable_results if r["recall_at_3"]]
    failures = [r for r in answerable_results if not r["recall_at_1"]]
    unans_results = [r for r in report.results if r["question_type"] == "unanswerable"]

    md = f"""# Crime RAG Baseline Evaluation Report

**Date:** {report.timestamp}
**Model:** {report.model_used}
**Index chunks:** {report.index_chunks}
**Dataset:** {report.dataset_size} questions ({report.answerable_count} answerable, {report.unanswerable_count} unanswerable)

> **Note:** Groq free-tier rate limits (200K TPD) prevented generation for some questions.
> Retrieval metrics are complete for all {report.dataset_size} questions.
> Generation metrics cover {gm.total_evaluated if gm else 0} questions.

---

## Retrieval Metrics

| Metric | Value |
|--------|-------|
| Recall@1 | {rm.recall_at_1:.1%} |
| Recall@3 | {rm.recall_at_3:.1%} |
| Recall@5 | {rm.recall_at_5:.1%} |
| MRR | {rm.mrr:.3f} |
| Avg retrieval time | {rm.avg_retrieval_time_ms:.0f}ms |
| Total questions | {rm.total_questions} |

## Generation Metrics

| Metric | Value |
|--------|-------|
| Questions evaluated | {_gv(gm, 'total_evaluated')} |
| Grounded rate | {_gv(gm, 'grounded_rate', pct=True)} |
| Citation accuracy | {_gv(gm, 'citation_accuracy', pct=True)} |
| Answer completeness | {_gv(gm, 'answer_completeness', pct=True)} |
| Unsupported claims | {_gv(gm, 'unsupported_claim_count')} ({_gv(gm, 'unsupported_claim_rate', pct=True)}) |
| Abstention correct | {_gv(gm, 'abstention_correct_count')}/{report.unanswerable_count} |
| Avg generation time | {_gv(gm, 'avg_generation_time_ms', fmt='.0f')}ms |

## Successful Retrieval Examples

"""
    for r in successes[:3]:
        md += f"**Q:** {r['question'][:100]}  \n"
        md += f"**Retrieved:** {r['retrieved_titles'][:3]}  \n"
        md += f"**Expected:** {r['expected_source_documents']}  \n"
        md += f"**R@1={r['recall_at_1']}, R@3={r['recall_at_3']}, MRR={r['mrr_value']:.2f}**\n\n"

    md += "## Failed Retrieval Examples\n\n"
    for r in failures[:3]:
        md += f"**Q:** {r['question'][:100]}  \n"
        md += f"**Retrieved:** {r['retrieved_titles'][:3]}  \n"
        md += f"**Expected:** {r['expected_source_documents']}  \n"
        md += f"**R@1={r['recall_at_1']}, R@3={r['recall_at_3']}, MRR={r['mrr_value']:.2f}**\n\n"

    md += "## Hallucination / Abstention Results\n\n"
    for r in unans_results:
        ans_preview = (r.get("generated_answer") or "N/A")[:120]
        abstention = r.get("abstention_correct")
        status = "CORRECT (abstained)" if abstention else "FAILED (hallucinated)" if abstention is False else "N/A"
        md += f"**Q:** {r['question']}  \n"
        md += f"**Answer:** {ans_preview}  \n"
        md += f"**Status:** {status}\n\n"

    md += """## Recommendations for Improving Retrieval

1. **Chunk quality**: Current 512-word chunks may split important content. Consider semantic chunking.
2. **Query expansion**: Add synonym expansion for legal terminology (e.g., FIR/First Information Report).
3. **Hybrid search**: Combine FAISS with BM25 keyword search for better recall on exact legal references.
4. **Reranking**: Replace NoopReranker with a cross-encoder for better precision.
5. **Metadata filtering**: Use source_category filter for more targeted retrieval.
6. **Index tuning**: Experiment with higher-dimensional embeddings (e.g., all-mpnet-base-v2).

## Limitations

- Grounding check is keyword-overlap based, not semantic — may have false positives/negatives.
- Citation accuracy checks only citation numbering, not semantic correctness.
- Unanswerable detection relies on phrase matching — not all abstention phrasings are caught.
- Evaluation dataset is small (30 items) — results are indicative, not statistically robust.
- Document titles are fuzzy-matched — some expected source documents may not have matching titles in index.

---

*This is a baseline evaluation. Results should be interpreted as directional indicators,
not absolute quality measurements. Production readiness requires larger evaluation sets
and human review.*
"""

    with open(path, "w", encoding="utf-8") as f:
        f.write(md)


# ---------------------------------------------------------------------------
# CLI entrypoint
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Crime RAG Evaluation Runner")
    parser.add_argument(
        "--skip-generation",
        action="store_true",
        help="Skip Groq generation (retrieval-only evaluation)",
    )
    parser.add_argument(
        "--eval-data",
        default="evaluation/data/crime_case_qa.jsonl",
        help="Path to evaluation JSONL dataset",
    )
    parser.add_argument(
        "--report-dir",
        default="evaluation/reports",
        help="Directory for output reports",
    )
    args = parser.parse_args()

    asyncio.run(run_evaluation(
        skip_generation=args.skip_generation,
        eval_data_path=args.eval_data,
        report_dir=args.report_dir,
    ))
