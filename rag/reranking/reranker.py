"""Reranking service for RAG."""

from abc import ABC, abstractmethod
from typing import Optional


class Reranker(ABC):
    """Abstract base class for reranking."""

    @abstractmethod
    async def rerank(
        self,
        query: str,
        chunks: list[dict],
        top_n: int = 5,
    ) -> list[dict]:
        """Rerank chunks by relevance.

        Args:
            query: Original query.
            chunks: Retrieved chunks.
            top_n: Number of results to return.

        Returns:
            Reranked chunks.
        """
        ...


class NoopReranker(Reranker):
    """No-op reranker that returns chunks as-is."""

    async def rerank(
        self,
        query: str,
        chunks: list[dict],
        top_n: int = 5,
    ) -> list[dict]:
        """Return chunks without reranking.

        Args:
            query: Original query.
            chunks: Retrieved chunks.
            top_n: Number of results to return.

        Returns:
            Chunks unchanged.
        """
        return chunks[:top_n]


class CrossEncoderReranker(Reranker):
    """Cross-encoder based reranker.

    Uses a cross-encoder model to score query-chunk pairs
    for more accurate relevance ranking.
    """

    def __init__(self, model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"):
        """Initialize cross-encoder reranker.

        Args:
            model_name: Name of the cross-encoder model.
        """
        self.model_name = model_name
        self._model = None

    def _load_model(self):
        """Lazy load the model."""
        if self._model is None:
            try:
                from sentence_transformers import CrossEncoder
                self._model = CrossEncoder(self.model_name)
            except ImportError:
                raise ImportError(
                    "sentence-transformers not installed. "
                    "Install with: pip install sentence-transformers"
                )

    async def rerank(
        self,
        query: str,
        chunks: list[dict],
        top_n: int = 5,
    ) -> list[dict]:
        """Rerank using cross-encoder.

        Args:
            query: Original query.
            chunks: Retrieved chunks.
            top_n: Number of results to return.

        Returns:
            Reranked chunks.
        """
        if not chunks:
            return []

        self._load_model()

        # Prepare pairs for cross-encoder
        pairs = [(query, chunk["content"]) for chunk in chunks]

        # Score pairs
        scores = self._model.predict(pairs)

        # Attach scores to chunks and sort
        for chunk, score in zip(chunks, scores):
            chunk["rerank_score"] = float(score)

        # Sort by rerank score (descending)
        reranked = sorted(chunks, key=lambda x: x.get("rerank_score", 0), reverse=True)

        return reranked[:top_n]
