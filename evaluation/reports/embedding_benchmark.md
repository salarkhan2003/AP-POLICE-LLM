# Embedding Model Benchmark Report

**Date:** 2026-09-08 12:55:15
**Dataset:** 36 questions, 537 source chunks

## Results

| Model | Dim | R@1 | R@3 | R@5 | MRR | Latency | Index Size |
|-------|-----|-----|-----|-----|-----|---------|------------|
| **all-MiniLM-L6-v2** | 384 | 47.2% (+0.0%) | 69.4% (+0.0%) | 75.0% (+0.0%) | 0.583 (+0.000) | 27ms | 0.8MB |
| **all-mpnet-base-v2** | 768 | 61.1% (+13.9%) | 77.8% (+8.3%) | 80.6% (+5.6%) | 0.683 (+0.100) | 31ms | 1.6MB |
| **bge-base-en-v1.5** | 768 | 55.6% (+8.3%) | 63.9% (-5.6%) | 77.8% (+2.8%) | 0.621 (+0.038) | 30ms | 1.6MB |
| **bge-small-en-v1.5** | 384 | 47.2% (+0.0%) | 63.9% (-5.6%) | 75.0% (+0.0%) | 0.573 (-0.011) | 28ms | 0.8MB |

## Failure Analysis

- **ranking_issue**: 11 cases
- **content_gap**: 5 cases
- **terminology_mismatch**: 3 cases
