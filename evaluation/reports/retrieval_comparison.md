# Retrieval Improvement Comparison Report

**Date:** 2026-09-08 12:39:17

## Retrieval Configuration Comparison

| Config | Recall@1 | Recall@3 | Recall@5 | MRR | Avg Time | Chunks |
|--------|----------|----------|----------|-----|----------|--------|
| **semantic_qe_hybrid** | 36.1% (-5.6%) | 66.7% (+2.8%) | 80.6% (+8.3%) | 0.535 (+0.003) | 0.535 (+0.003) | 498ms | 433 |

## Error Analysis — Failed Retrieval Cases

### Case 1: What does the Bharatiya Nyaya Sanhita (BNS) say about punishment for murder?...

- **Expected:** ['Bns']
- **Baseline retrieved:** ['Sho Booklet English Hindi 1 1', 'Bns', 'Bns']
- **Baseline R@1:** False, R@3: True
- **Best config R@1:** False, R@3: True
- **Best config retrieved:** ['Sho Booklet English Hindi 1 1', 'Bns', 'Bns']
- **Diagnosis:** Expected document IS in results but not in top-1. Ranking needs improvement.

### Case 2: What are the key provisions of the Bharatiya Nagarik Suraksha Sanhita (BNSS) reg...

- **Expected:** ['Guidelines Bnss', 'Sop Fir Registration']
- **Baseline retrieved:** ['Sho Booklet English Hindi 1 1', 'Guidelines Bnss', 'Guidelines Bnss']
- **Baseline R@1:** False, R@3: True
- **Best config R@1:** False, R@3: True
- **Best config retrieved:** ['Sho Booklet English Hindi 1 1', 'Guidelines Bnss', 'Guidelines Bnss']
- **Diagnosis:** Expected document IS in results but not in top-1. Ranking needs improvement.

### Case 3: What is the role of the SHO in maintaining law and order?...

- **Expected:** ['Sho Booklet English Hindi 1 1']
- **Baseline retrieved:** ['Bns', 'Sho Booklet English Hindi 1 1', 'Sho Booklet English Hindi 1 1']
- **Baseline R@1:** False, R@3: True
- **Best config R@1:** False, R@3: True
- **Best config retrieved:** ['Bns', 'Sho Booklet English Hindi 1 1', 'Sho Booklet English Hindi 1 1']
- **Diagnosis:** Expected document IS in results but not in top-1. Ranking needs improvement.

### Case 4: What procedures must be followed when recording a dying declaration?...

- **Expected:** ['Sho Booklet English Hindi 1 1']
- **Baseline retrieved:** ['Final Bsa Book', 'Bns', 'Bns']
- **Baseline R@1:** False, R@3: False
- **Best config R@1:** False, R@3: False
- **Best config retrieved:** ['Final Bsa Book', 'Bns', 'Bns']
- **Diagnosis:** No overlap between expected and retrieved documents. SHO booklet content may have different terminology than query.

### Case 5: What are the guidelines for conducting a search and seizure operation?...

- **Expected:** ['Guidelines Bnss']
- **Baseline retrieved:** ['Sho Booklet English Hindi 1 1', 'Sho Booklet English Hindi 1 1', 'Bns']
- **Baseline R@1:** False, R@3: True
- **Best config R@1:** False, R@3: True
- **Best config retrieved:** ['Sho Booklet English Hindi 1 1', 'Sho Booklet English Hindi 1 1', 'Bns']
- **Diagnosis:** No overlap between expected and retrieved documents. BNS content may be fragmented across many chunks, making keyword matching difficult.

### Case 6: What is the procedure for recording statements of witnesses under Section 161 Cr...

- **Expected:** ['Sop Fir Registration', 'Guidelines Bnss']
- **Baseline retrieved:** ['Final Bsa Book', 'Final Bsa Book', 'Final Bsa Book']
- **Baseline R@1:** False, R@3: False
- **Best config R@1:** False, R@3: False
- **Best config retrieved:** ['Final Bsa Book', 'Final Bsa Book', 'Final Bsa Book']
- **Diagnosis:** Expected document IS in results but not in top-1. Ranking needs improvement.

### Case 7: What are the powers of a Station House Officer regarding station diary entries?...

- **Expected:** ['Sho Booklet English Hindi 1 1']
- **Baseline retrieved:** ['Sop Fir Registration', 'Sop Fir Registration', 'Sop Fir Registration']
- **Baseline R@1:** False, R@3: False
- **Best config R@1:** False, R@3: False
- **Best config retrieved:** ['Sop Fir Registration', 'Sop Fir Registration', 'Sop Fir Registration']
- **Diagnosis:** Expected document IS in results but not in top-1. Ranking needs improvement.

### Case 8: What sections of BNS deal with offences against the state?...

- **Expected:** ['Bns']
- **Baseline retrieved:** ['Sho Booklet English Hindi 1 1', 'Sho Booklet English Hindi 1 1', 'Sho Booklet English Hindi 1 1']
- **Baseline R@1:** False, R@3: False
- **Best config R@1:** False, R@3: False
- **Best config retrieved:** ['Sho Booklet English Hindi 1 1', 'Sho Booklet English Hindi 1 1', 'Sho Booklet English Hindi 1 1']
- **Diagnosis:** No overlap between expected and retrieved documents. BNS content may be fragmented across many chunks, making keyword matching difficult.

### Case 9: What is the procedure for handling juveniles in conflict with law?...

- **Expected:** ['Sho Booklet English Hindi 1 1']
- **Baseline retrieved:** ['Guidelines Bnss', 'Sho Booklet English Hindi 1 1', 'Bns']
- **Baseline R@1:** False, R@3: True
- **Best config R@1:** False, R@3: True
- **Best config retrieved:** ['Guidelines Bnss', 'Sho Booklet English Hindi 1 1', 'Bns']
- **Diagnosis:** Expected document IS in results but not in top-1. Ranking needs improvement.

### Case 10: What are the requirements for conducting a test identification parade (TIP)?...

- **Expected:** ['Guidelines Bnss']
- **Baseline retrieved:** ['Final Bsa Book', 'Sop Fir Registration', 'Sop Fir Registration']
- **Baseline R@1:** False, R@3: False
- **Best config R@1:** False, R@3: False
- **Best config retrieved:** ['Final Bsa Book', 'Sop Fir Registration', 'Sop Fir Registration']
- **Diagnosis:** No overlap between expected and retrieved documents. BNS content may be fragmented across many chunks, making keyword matching difficult.

### Case 11: What provisions exist under BNSS for protection of witnesses?...

- **Expected:** ['Guidelines Bnss']
- **Baseline retrieved:** ['Final Bsa Book', 'Final Bsa Book', 'Final Bsa Book']
- **Baseline R@1:** False, R@3: False
- **Best config R@1:** False, R@3: False
- **Best config retrieved:** ['Final Bsa Book', 'Final Bsa Book', 'Final Bsa Book']
- **Diagnosis:** No overlap between expected and retrieved documents. BNS content may be fragmented across many chunks, making keyword matching difficult.

### Case 12: What is the procedure for handling a missing persons complaint?...

- **Expected:** ['Sho Booklet English Hindi 1 1']
- **Baseline retrieved:** ['Sop Fir Registration', 'Sop Fir Registration', 'Sop Fir Registration']
- **Baseline R@1:** False, R@3: False
- **Best config R@1:** False, R@3: False
- **Best config retrieved:** ['Sop Fir Registration', 'Sop Fir Registration', 'Sop Fir Registration']
- **Diagnosis:** No overlap between expected and retrieved documents. SHO booklet content may have different terminology than query.

