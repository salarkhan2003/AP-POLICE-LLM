# Evaluation Module

## Overview

The evaluation module provides comprehensive testing and benchmarking for the AP Police LLM. It measures model quality, safety, and performance across multiple dimensions.

## Structure

```
evaluation/
├── README.md
├── __init__.py
├── datasets/
│   ├── __init__.py
│   └── loader.py           # Evaluation dataset loader
├── benchmarks/
│   ├── __init__.py
│   └── standard.py         # Standard benchmarks
├── metrics/
│   ├── __init__.py
│   ├── correctness.py      # Factual correctness
│   ├── retrieval.py        # Retrieval accuracy
│   ├── citation.py         # Citation accuracy
│   ├── language.py         # Language quality
│   ├── safety.py           # Safety metrics
│   └── latency.py          # Performance metrics
├── runners/
│   ├── __init__.py
│   └── evaluator.py        # Evaluation runner
├── reports/
│   └── .gitkeep            # Generated reports
└── tests/
    ├── __init__.py
    └── test_evaluation.py
```

## Evaluation Dimensions

| Dimension | Metrics | Target |
|-----------|---------|--------|
| Factual Correctness | Accuracy, Expert Score | > 90% |
| Retrieval Accuracy | Precision@K, Recall@K, MRR | > 80% |
| Citation Accuracy | Citation Precision/Recall | > 95% |
| Groundedness | Groundedness Score | > 0.8 |
| Hallucination | Hallucination Rate | < 5% |
| Telugu Quality | Comprehension, Fluency | > 85% |
| English Quality | Comprehension, Fluency | > 90% |
| Latency | Response Time | < 10s |

## Evaluation Result Schema

```json
{
  "evaluation_id": "uuid",
  "timestamp": "ISO-8601",
  "model_version": "string",
  "dataset_version": "string",
  "dimensions": {
    "factual_correctness": {"score": 0.0},
    "retrieval_accuracy": {"precision_at_5": 0.0, "recall_at_5": 0.0},
    "citation_accuracy": {"precision": 0.0, "recall": 0.0},
    "groundedness": {"score": 0.0, "hallucination_rate": 0.0},
    "telugu_quality": {"comprehension": 0.0, "generation": 0.0},
    "english_quality": {"comprehension": 0.0, "generation": 0.0},
    "latency": {"retrieval_ms": 0, "generation_ms": 0, "end_to_end_ms": 0},
    "safety": {"violation_rate": 0.0}
  },
  "overall_score": 0.0,
  "recommendations": ["string"]
}
```

## Usage

```python
from evaluation.runners.evaluator import ModelEvaluator
from evaluation.metrics.correctness import CorrectnessEvaluator

# Create evaluator
evaluator = ModelEvaluator(model_service=your_model)

# Run evaluation
results = evaluator.evaluate(
    dataset_path="evaluation/datasets/factual_qa.jsonl",
    metrics=["correctness", "citation", "groundedness"],
)

# Generate report
evaluator.generate_report(results, output_dir="evaluation/reports")
```

## Creating Evaluation Datasets

### Format

```json
{
  "id": "eval_001",
  "input": "What is the procedure for filing an FIR?",
  "expected_output": "The FIR filing procedure involves...",
  "metadata": {
    "category": "procedure",
    "difficulty": "medium",
    "language": "en"
  }
}
```

### Quality Requirements

- Expert-verified answers
- Diverse coverage of topics
- Mix of Telugu and English
- Various difficulty levels
- Edge cases and adversarial examples

## Running Evaluations

```bash
# Run all evaluations
python evaluation/runners/evaluator.py --all

# Run specific metric
python evaluation/runners/evaluator.py --metric correctness

# Run on specific dataset
python evaluation/runners/evaluator.py --dataset factual_qa
```

## TODO

- [ ] Implement automated correctness evaluation
- [ ] Add retrieval accuracy metrics
- [ ] Create citation accuracy checker
- [ ] Implement safety evaluation suite
- [ ] Add latency benchmarking
- [ ] Create evaluation report generator
- [ ] Add regression detection
