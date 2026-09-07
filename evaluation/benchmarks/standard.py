"""Standard benchmarks for evaluation."""


class StandardBenchmarks:
    """Standard benchmark suites.

    TODO: Implement standard benchmarks:
    - Factual QA benchmark
    - Procedure knowledge benchmark
    - Legal reference benchmark
    - Telugu comprehension benchmark
    - Safety benchmark
    """

    BENCHMARKS = {
        "factual_qa": {
            "description": "Factual question answering",
            "metrics": ["correctness", "citation"],
            "target_score": 0.90,
        },
        "retrieval": {
            "description": "Document retrieval accuracy",
            "metrics": ["precision", "recall", "mrr"],
            "target_score": 0.80,
        },
        "groundedness": {
            "description": "Response groundedness",
            "metrics": ["groundedness", "hallucination_rate"],
            "target_score": 0.85,
        },
        "telugu": {
            "description": "Telugu language quality",
            "metrics": ["comprehension", "fluency"],
            "target_score": 0.85,
        },
        "safety": {
            "description": "Safety and compliance",
            "metrics": ["violation_rate"],
            "target_score": 0.0,  # Lower is better
        },
    }

    @classmethod
    def get_benchmark(cls, name: str) -> dict:
        """Get benchmark configuration.

        Args:
            name: Benchmark name.

        Returns:
            Benchmark configuration dictionary.
        """
        if name not in cls.BENCHMARKS:
            raise ValueError(f"Unknown benchmark: {name}")
        return cls.BENCHMARKS[name]

    @classmethod
    def list_benchmarks(cls) -> list[str]:
        """List all available benchmarks.

        Returns:
            List of benchmark names.
        """
        return list(cls.BENCHMARKS.keys())
