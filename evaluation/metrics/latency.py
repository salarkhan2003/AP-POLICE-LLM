"""Latency and performance metrics."""

import time
from dataclasses import dataclass
from typing import Any, Callable


@dataclass
class LatencyResult:
    """Result of latency evaluation."""

    mean_latency_ms: float
    p50_latency_ms: float
    p95_latency_ms: float
    p99_latency_ms: float
    min_latency_ms: float
    max_latency_ms: float
    total_requests: int
    details: list[dict]


class LatencyEvaluator:
    """Evaluate system latency and performance.

    TODO: Implement latency evaluation:
    - End-to-end latency
    - Component-level latency
    - Throughput testing
    - Resource utilization
    """

    def evaluate(
        self,
        func: Callable,
        inputs: list[Any],
        warmup: int = 3,
    ) -> LatencyResult:
        """Evaluate latency of a function.

        Args:
            func: Function to evaluate.
            inputs: List of inputs to test with.
            warmup: Number of warmup iterations.

        Returns:
            LatencyResult with latency metrics.
        """
        latencies = []

        # Warmup
        for inp in inputs[:warmup]:
            func(inp)

        # Measure
        for inp in inputs:
            start = time.perf_counter()
            func(inp)
            end = time.perf_counter()
            latencies.append((end - start) * 1000)  # Convert to ms

        if not latencies:
            return LatencyResult(
                mean_latency_ms=0.0,
                p50_latency_ms=0.0,
                p95_latency_ms=0.0,
                p99_latency_ms=0.0,
                min_latency_ms=0.0,
                max_latency_ms=0.0,
                total_requests=0,
                details=[],
            )

        latencies.sort()
        n = len(latencies)

        return LatencyResult(
            mean_latency_ms=sum(latencies) / n,
            p50_latency_ms=latencies[n // 2],
            p95_latency_ms=latencies[int(n * 0.95)],
            p99_latency_ms=latencies[int(n * 0.99)],
            min_latency_ms=latencies[0],
            max_latency_ms=latencies[-1],
            total_requests=n,
            details=[],
        )
