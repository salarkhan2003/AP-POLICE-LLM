"""Tests for evaluation components."""

from evaluation.metrics.correctness import CorrectnessEvaluator
from evaluation.metrics.retrieval import RetrievalEvaluator
from evaluation.metrics.citation import CitationEvaluator
from evaluation.metrics.latency import LatencyEvaluator
from evaluation.benchmarks.standard import StandardBenchmarks


class TestCorrectnessEvaluator:
    """Tests for CorrectnessEvaluator."""

    def test_exact_match(self):
        """Test exact match scoring."""
        evaluator = CorrectnessEvaluator()
        predictions = ["The answer is 42", "Hello world"]
        references = ["The answer is 42", "Hello world"]
        result = evaluator.evaluate(predictions, references)
        assert result.score == 1.0
        assert result.correct_count == 2

    def test_partial_match(self):
        """Test partial match scoring."""
        evaluator = CorrectnessEvaluator()
        predictions = ["The answer is 42", "Wrong answer"]
        references = ["The answer is 42", "Hello world"]
        result = evaluator.evaluate(predictions, references)
        assert result.score == 0.5
        assert result.correct_count == 1


class TestRetrievalEvaluator:
    """Tests for RetrievalEvaluator."""

    def test_perfect_retrieval(self):
        """Test perfect retrieval."""
        evaluator = RetrievalEvaluator()
        retrieved = [["doc1", "doc2", "doc3"]]
        relevant = [["doc1", "doc2", "doc3"]]
        result = evaluator.evaluate(retrieved, relevant, k=3)
        assert result.precision_at_k == 1.0
        assert result.recall_at_k == 1.0


class TestCitationEvaluator:
    """Tests for CitationEvaluator."""

    def test_perfect_citations(self):
        """Test perfect citation accuracy."""
        evaluator = CitationEvaluator()
        responses = ["Response with citation"]
        citations = [[{"document_id": "doc1"}]]
        relevant = [["doc1"]]
        result = evaluator.evaluate(responses, citations, relevant)
        assert result.precision == 1.0
        assert result.recall == 1.0


class TestLatencyEvaluator:
    """Tests for LatencyEvaluator."""

    def test_basic_latency(self):
        """Test basic latency measurement."""
        evaluator = LatencyEvaluator()
        func = lambda x: x * 2
        inputs = [1, 2, 3, 4, 5]
        result = evaluator.evaluate(func, inputs, warmup=1)
        assert result.total_requests == 5
        assert result.mean_latency_ms >= 0


class TestStandardBenchmarks:
    """Tests for StandardBenchmarks."""

    def test_list_benchmarks(self):
        """Test listing benchmarks."""
        benchmarks = StandardBenchmarks.list_benchmarks()
        assert "factual_qa" in benchmarks
        assert "retrieval" in benchmarks

    def test_get_benchmark(self):
        """Test getting benchmark config."""
        benchmark = StandardBenchmarks.get_benchmark("factual_qa")
        assert "metrics" in benchmark
        assert "target_score" in benchmark
