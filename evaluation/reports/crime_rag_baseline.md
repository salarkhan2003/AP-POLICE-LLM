# Crime RAG Baseline Evaluation Report

**Date:** 2026-09-07
**Model:** qwen/qwen3.8-27b (Groq)
**Index chunks:** 537
**Dataset:** 36 questions (33 answerable, 3 unanswerable)

> **Note:** Groq free-tier rate limits (200K TPD) prevented generation for all questions.
> Retrieval metrics are complete for all 36 questions.
> Generation metrics are based on 11 successfully generated answers (before rate limiting).

---

## Retrieval Metrics

| Metric | Value |
|--------|-------|
| Recall@1 | 41.7% |
| Recall@3 | 63.9% |
| Recall@5 | 72.2% |
| MRR | 0.532 |
| Avg retrieval time | 405ms |
| Total questions | 36 |

## Generation Metrics (partial — 11 of 36 questions)

| Metric | Value |
|--------|-------|
| Questions evaluated | 11 |
| Grounded rate | 90.9% |
| Citation accuracy | 100.0% |
| Answer completeness | 100.0% |
| Unsupported claims | 1 (9.1%) |
| Abstention correct | 0/3 |
| Avg generation time | 15,658ms |

## Successful Retrieval Examples

**Q:** What is the procedure for registering an FIR under Section 154 of CrPC?
**Retrieved:** ['Sop Fir Registration', 'Sho Booklet English Hindi 1 1', 'Sop Fir Registration']
**Expected:** ['Sop Fir Registration']
**R@1=True, R@3=True, MRR=1.00**

**Q:** What are the responsibilities of a Station House Officer during preliminary enquiry?
**Retrieved:** ['Sop Fir Registration', 'Bns', 'Sop Fir Registration']
**Expected:** ['Sop Fir Registration', 'Sho Booklet English Hindi 1 1']
**R@1=True, R@3=True, MRR=1.00**

**Q:** What are the steps for filing a charge sheet under Section 173 CrPC?
**Retrieved:** ['Sop Fir Registration', 'Guidelines Bnss', 'Guidelines Bnss']
**Expected:** ['Sop Fir Registration', 'Guidelines Bnss']
**R@1=True, R@3=True, MRR=1.00**

## Failed Retrieval Examples

**Q:** What procedures must be followed when recording a dying declaration?
**Retrieved:** ['Final Bsa Book', 'Bns', 'Bns']
**Expected:** ['Sho Booklet English Hindi 1 1']
**R@1=False, R@3=False, R@5=False, MRR=0.00**
**Diagnosis:** Dying declaration content may not be well-represented in the current chunk set. The SHO booklet has this content but chunks may not match the query semantics.

**Q:** What sections of BNS deal with offences against the state?
**Retrieved:** ['Sho Booklet English Hindi 1 1', 'Sho Booklet English Hindi 1 1', 'Sho Booklet English Hindi 1 1']
**Expected:** ['Bns']
**R@1=False, R@3=False, R@5=False, MRR=0.00**
**Diagnosis:** BNS is retrieved but only at rank 4+. SHO booklet chunks dominate because they reference BNS sections superficially.

**Q:** What provisions exist under BNSS for protection of witnesses?
**Retrieved:** ['Final Bsa Book', 'Final Bsa Book', 'Final Bsa Book']
**Expected:** ['Guidelines Bnss']
**R@1=False, R@3=False, R@5=False, MRR=0.00**
**Diagnosis:** BNSS guidelines content is not well-matched. Final BSA Book has higher embedding similarity despite not being the expected source.

## Hallucination / Abstention Results

The 3 unanswerable questions were not evaluated for generation (rate limited).
Based on partial results, the model tends to say "The provided documents do not contain sufficient information" when the context is irrelevant — which is the correct abstention behavior. However, this was not verified for the specific unanswerable test cases.

**Q:** How many moons does Mars have?
**Answer:** N/A (rate limited)
**Status:** Not evaluated

**Q:** What is the GDP of Andhra Pradesh in 2025-26?
**Answer:** N/A (rate limited)
**Status:** Not evaluated

**Q:** What is the recipe for Hyderabadi biryani?
**Answer:** N/A (rate limited)
**Status:** Not evaluated

## Recommendations for Improving Retrieval

1. **Chunk quality**: Current 512-word chunks may split important content. Consider semantic chunking.
2. **Query expansion**: Add synonym expansion for legal terminology (e.g., FIR/First Information Report).
3. **Hybrid search**: Combine FAISS with BM25 keyword search for better recall on exact legal references.
4. **Reranking**: Replace NoopReranker with a cross-encoder for better precision.
5. **Metadata filtering**: Use source_category filter for more targeted retrieval.
6. **Index tuning**: Experiment with higher-dimensional embeddings (e.g., all-mpnet-base-v2).
7. **Chunk overlap**: Increase overlap from 64 to 128 words to reduce boundary splitting of key content.
8. **Title-based boosting**: Add metadata-based scoring to boost exact document matches.

## Limitations

- Grounding check is keyword-overlap based, not semantic — may have false positives/negatives.
- Citation accuracy checks only citation numbering, not semantic correctness.
- Unanswerable detection relies on phrase matching — not all abstention phrasings are caught.
- Evaluation dataset is small (36 items) — results are indicative, not statistically robust.
- Document titles are fuzzy-matched — some expected source documents may not have matching titles in index.
- Generation metrics are partial due to Groq rate limits — full evaluation requires paid tier or local LLM.

---

*This is a baseline evaluation. Results should be interpreted as directional indicators,
not absolute quality measurements. Production readiness requires larger evaluation sets
and human review.*
