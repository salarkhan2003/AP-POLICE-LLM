"""Hybrid retrieval combining FAISS dense search with BM25 keyword search.

Uses reciprocal rank fusion (RRF) to combine results from both methods.
Modular — can be used with or without each component.
"""

import math
import logging
from typing import Optional

from rag.embeddings.embedding_service import EmbeddingService
from rag.vector_store.faiss_store import FaissVectorStore, SearchResult
from rag.retrieval.query_expander import extract_keywords

logger = logging.getLogger(__name__)


class BM25Index:
    """Simple BM25 index using rank_bm25."""

    def __init__(self):
        self._bm25 = None
        self._docs: list[dict] = []
        self._doc_ids: list[str] = []

    def build(self, chunks: list[dict]):
        """Build BM25 index from chunks."""
        try:
            from rank_bm25 import BM25Okapi
        except ImportError:
            raise ImportError("rank_bm25 not installed. pip install rank_bm25")

        self._docs = chunks
        self._doc_ids = [c.get("id", str(i)) for i, c in enumerate(chunks)]

        # Tokenize documents
        tokenized_docs = [
            self._tokenize(c.get("content", "")) for c in chunks
        ]

        self._bm25 = BM25Okapi(tokenized_docs)
        logger.info(f"BM25 index built: {len(chunks)} documents")

    def search(self, query: str, top_k: int = 10) -> list[dict]:
        """Search BM25 index."""
        if self._bm25 is None:
            return []

        tokenized_query = self._tokenize(query)
        scores = self._bm25.get_scores(tokenized_query)

        # Get top-k indices
        ranked_indices = sorted(
            range(len(scores)), key=lambda i: scores[i], reverse=True
        )[:top_k]

        results = []
        for idx in ranked_indices:
            if scores[idx] > 0:
                chunk = self._docs[idx].copy()
                chunk["bm25_score"] = float(scores[idx])
                results.append(chunk)

        return results

    def _tokenize(self, text: str) -> list[str]:
        """Simple tokenization for BM25."""
        import re
        tokens = re.findall(r"\b[a-zA-Z]+\b", text.lower())
        # Keep meaningful tokens (3+ chars or known abbreviations)
        return [t for t in tokens if len(t) >= 2]


class HybridRetriever:
    """Hybrid retriever combining FAISS + BM25 with reciprocal rank fusion.

    Usage:
        retriever = HybridRetriever(faiss_store, embedding_service)
        await retriever.build_bm25_index(chunks)
        results = await retriever.retrieve("query", top_k=5)
    """

    def __init__(
        self,
        faiss_store: FaissVectorStore,
        embedding_service: EmbeddingService,
        faiss_weight: float = 0.6,
        bm25_weight: float = 0.4,
        rrf_k: int = 60,
    ):
        """Initialize hybrid retriever.

        Args:
            faiss_store: FAISS vector store for dense retrieval.
            embedding_service: Embedding service for query encoding.
            faiss_weight: Weight for FAISS results in fusion.
            bm25_weight: Weight for BM25 results in fusion.
            rrf_k: RRF constant (higher = less weight on rank).
        """
        self.faiss_store = faiss_store
        self.embedding_service = embedding_service
        self.faiss_weight = faiss_weight
        self.bm25_weight = bm25_weight
        self.rrf_k = rrf_k
        self._bm25_index = BM25Index()

    async def build_bm25_index(self, chunks: list[dict]):
        """Build BM25 index from chunk metadata (already in FAISS)."""
        self._bm25_index.build(chunks)

    async def retrieve(
        self,
        query: str,
        top_k: int = 5,
        search_k: int = 20,
    ) -> list[dict]:
        """Retrieve using hybrid search with reciprocal rank fusion.

        Args:
            query: Search query.
            top_k: Final number of results.
            search_k: Number of candidates from each method before fusion.

        Returns:
            Fused and ranked list of chunk dicts.
        """
        # FAISS dense retrieval
        query_embedding = await self.embedding_service.embed_query(query)
        faiss_results = await self.faiss_store.search(
            query_embedding=query_embedding,
            top_k=search_k,
        )

        # BM25 keyword retrieval
        bm25_results = self._bm25_index.search(query, top_k=search_k)

        # Reciprocal rank fusion
        fused = self._rrf_fusion(faiss_results, bm25_results)

        return fused[:top_k]

    def _rrf_fusion(
        self,
        faiss_results: list[SearchResult],
        bm25_results: list[dict],
    ) -> list[dict]:
        """Reciprocal rank fusion of FAISS and BM25 results.

        RRF score = sum(weight / (k + rank)) for each result list.
        """
        score_map: dict[str, dict] = {}

        # Process FAISS results
        for rank, result in enumerate(faiss_results):
            chunk_id = result.chunk_id
            if chunk_id not in score_map:
                score_map[chunk_id] = self._result_to_dict(result)
                score_map[chunk_id]["_rrf_score"] = 0.0
            score_map[chunk_id]["_rrf_score"] += (
                self.faiss_weight / (self.rrf_k + rank + 1)
            )

        # Process BM25 results
        for rank, result in enumerate(bm25_results):
            chunk_id = result.get("id", "")
            if chunk_id not in score_map:
                score_map[chunk_id] = result.copy()
                score_map[chunk_id]["_rrf_score"] = 0.0
            score_map[chunk_id]["_rrf_score"] += (
                self.bm25_weight / (self.rrf_k + rank + 1)
            )

        # Sort by RRF score
        fused = sorted(
            score_map.values(),
            key=lambda x: x.get("_rrf_score", 0),
            reverse=True,
        )

        # Clean up internal score key and add combined score
        for item in fused:
            item["score"] = item.pop("_rrf_score", 0.0)

        return fused

    def _result_to_dict(self, result: SearchResult) -> dict:
        """Convert SearchResult to dict."""
        return {
            "id": result.chunk_id,
            "document_id": result.document_id,
            "content": result.content,
            "score": result.score,
            "title": result.title,
            "document_type": result.document_type,
            "page_number": result.page_number,
            "metadata": result.metadata,
        }
