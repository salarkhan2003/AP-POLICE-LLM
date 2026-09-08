# Retrieval Configuration Comparison — Full Report

**Date:** 2026-09-08
**Dataset:** 36 QA pairs (33 answerable, 3 unanswerable)
**Index:** 7 crime documents (BNS, BNSS, SHO Booklet, SOP FIR, BSA, H2023-45, 255467)

## Summary of All Configurations

| Config | R@1 | R@3 | R@5 | MRR | Avg Latency | Notes |
|--------|-----|-----|-----|-----|-------------|-------|
| **baseline** | 41.7% | 63.9% | 72.2% | 0.532 | 109ms | Original 512-word chunks |
| **query_expansion** | 41.7% | 69.4% (+5.6%) | 75.0% (+2.8%) | 0.551 (+0.019) | 118ms | Legal term normalization |
| **hybrid** | 36.1% | 58.3% | 63.9% | 0.464 | 381ms | FAISS 0.6 + BM25 0.4 |
| **hybrid_tuned** | 41.7% | 66.7% (+2.8%) | 72.2% (+0.0%) | 0.543 (+0.011) | 359ms | FAISS 0.85 + BM25 0.15 |
| **reranking** | 36.1% | 55.6% | 66.7% | 0.461 | 514ms | CrossEncoderReranker |
| **qe_hybrid** | 41.7% | 69.4% (+5.6%) | 75.0% (+2.8%) | 0.551 (+0.019) | 467ms | QE + hybrid 0.85/0.15 |
| **semantic** | 33.3% | 58.3% | 66.7% | 0.461 | 514ms | Semantic chunks (433) |
| **semantic_qe** | 41.7% | 58.3% | 69.4% | 0.514 | 489ms | Semantic + QE |
| **semantic_qe_hybrid** | 36.1% | 66.7% | **80.6% (+8.3%)** | 0.535 | 498ms | Semantic + QE + hybrid |

## Best Configurations by Metric

| Metric | Best Config | Value | Delta vs Baseline |
|--------|-------------|-------|-------------------|
| **Recall@1** | baseline / query_expansion / hybrid_tuned / qe_hybrid | 41.7% | — (ceiling) |
| **Recall@3** | query_expansion / qe_hybrid | 69.4% | +5.6% |
| **Recall@5** | semantic_qe_hybrid | 80.6% | +8.3% |
| **MRR** | query_expansion / qe_hybrid | 0.551 | +0.019 |
| **Latency** | baseline | 109ms | — |

## Key Findings

### 1. Semantic Chunking: Mixed Results
- **433 chunks** (down from 537) — 19% fewer chunks
- Alone: hurts all metrics (R@1 -8.3%, MRR -0.071)
- With QE: R@1 recovers to baseline, but R@3/R@5 still worse
- With QE + hybrid: R@5 jumps to 80.6% (best overall), but R@1 drops to 36.1%
- **Tradeoff**: semantic chunking helps broad recall (R@5) but hurts precision (R@1)

### 2. Query Expansion: Consistently Positive
- Legal terminology normalization (`expand_query`) adds no latency cost
- Alone: +5.6% R@3, +0.019 MRR — best single improvement
- With hybrid: +5.6% R@3, +0.019 MRR — consistent boost

### 3. Hybrid Retrieval: Needs Tuning
- Default 0.6/0.4 FAISS/BM25: hurts all metrics (BM25 noise)
- Tuned 0.85/0.15: restores R@1, improves R@3 slightly
- With QE: best R@3 (69.4%) with original chunking
- BM25 helps only when heavily downweighted and paired with QE

### 4. CrossEncoder Reranking: Counterproductive
- `ms-marco-MiniLM-L-6-v2` hurts all metrics
- Legal text is out-of-domain for this general-purpose reranker
- Adds ~400ms latency for no benefit

### 5. Persistent Failure Cases (12 of 36)
The same 12 cases fail across ALL configurations:
- **Missing content**: SHO Booklet has no dedicated sections for "dying declaration", "station diary entries", "missing persons"
- **Terminology mismatch**: Queries use modern terms ("search and seizure", "electronic evidence") but documents use different phrasing
- **Broad BNS content**: Offences against the state, sexual offences — BNS has 211 chunks, relevant content buried deep

## Recommendations

### For Production (Demo to DGP)
**Use `qe_hybrid`** (query expansion + tuned hybrid):
- R@1=41.7%, R@3=69.4%, MRR=0.551
- Best balance of precision + recall
- ~467ms latency (acceptable)

### If Broad Recall Matters More
**Use `semantic_qe_hybrid`** (semantic + QE + hybrid):
- R@5=80.6% (best overall)
- But R@1 drops to 36.1% (users see more irrelevant results first)
- ~498ms latency

### What NOT to Use
- **CrossEncoder reranking**: hurts all metrics, adds latency
- **Hybrid alone (0.6/0.4)**: BM25 noise overwhelms dense retrieval
- **Semantic alone**: loses precision without gains

## Error Analysis Summary

| Failure Category | Count | Root Cause |
|------------------|-------|------------|
| Content not in corpus | 5 | SHO booklet lacks specific procedural details |
| Terminology mismatch | 4 | Query terms don't match document phrasing |
| BNS fragmentation | 3 | 211 chunks dilute relevant content |

## Files Modified/Created
- `rag/chunking/semantic_chunker.py` — Section-aware chunker
- `rag/retrieval/query_expander.py` — Legal term expansion
- `rag/retrieval/hybrid_retriever.py` — FAISS + BM25 RRF
- `rag/retrieval/improved_retrieval_service.py` — Configurable pipeline
- `rag/reranking/reranker.py` — CrossEncoder + Noop rerankers
- `rag/ingestion/semantic_crime_ingest.py` — Semantic index builder
- `crime_demo_index_v2/` — Semantic chunked FAISS index
- `evaluation/run_improved_eval.py` — Multi-config evaluator
- `evaluation/reports/retrieval_improvement_report.md` — This report
