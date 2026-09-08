"""Improved retrieval service with configurable enhancements.

Supports:
- Query preprocessing/expansion
- Hybrid retrieval (FAISS + BM25)
- Cross-encoder reranking
- All combinations of the above

Does NOT modify the original RetrievalService.
"""

import time
import logging
from dataclasses import dataclass
from typing import Optional

from rag.embeddings.embedding_service import EmbeddingService, SentenceTransformerEmbedding
from rag.vector_store.faiss_store import FaissVectorStore, SearchResult
from rag.retrieval.query_expander import preprocess_query
from rag.retrieval.hybrid_retriever import HybridRetriever
from rag.reranking.reranker import Reranker, NoopReranker, CrossEncoderReranker

logger = logging.getLogger(__name__)


@dataclass
class ImprovedRetrievalResult:
    """Result from improved retrieval service."""
    chunks: list[dict]
    query: str
    processed_query: str
    total_results: int
    retrieval_time_ms: float
    method: str = "dense"


class ImprovedRetrievalService:
    """Configurable retrieval service with improvement modules.

    Each improvement can be enabled/disabled independently:
    - query_expansion: normalize + expand legal terminology
    - hybrid: combine FAISS + BM25
    - reranker: cross-encoder reranking
    """

    def __init__(
        self,
        embedding_service: EmbeddingService,
        vector_store: FaissVectorStore,
        all_chunks: Optional[list[dict]] = None,
        use_query_expansion: bool = False,
        use_hybrid: bool = False,
        use_reranker: bool = False,
        reranker_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2",
        faiss_weight: float = 0.6,
        bm25_weight: float = 0.4,
        top_k: int = 5,
        search_k: int = 20,
    ):
        self.embedding_service = embedding_service
        self.vector_store = vector_store
        self.use_query_expansion = use_query_expansion
        self.use_hybrid = use_hybrid
        self.use_reranker = use_reranker
        self.top_k = top_k
        self.search_k = search_k

        # Hybrid retriever
        self._hybrid = None
        if use_hybrid:
            self._hybrid = HybridRetriever(
                faiss_store=vector_store,
                embedding_service=embedding_service,
                faiss_weight=faiss_weight,
                bm25_weight=bm25_weight,
            )
            if all_chunks:
                import asyncio
                try:
                    loop = asyncio.get_event_loop()
                    if loop.is_running():
                        # Cannot await in sync init — store chunks for lazy build
                        self._pending_chunks = all_chunks
                    else:
                        loop.run_until_complete(self._hybrid.build_bm25_index(all_chunks))
                except RuntimeError:
                    self._pending_chunks = all_chunks

        # Reranker
        self._reranker: Reranker = NoopReranker()
        if use_reranker:
            self._reranker = CrossEncoderReranker(model_name=reranker_model)

    async def _ensure_bm25(self):
        """Lazy-build BM25 index if pending."""
        if hasattr(self, "_pending_chunks") and self._pending_chunks:
            await self._hybrid.build_bm25_index(self._pending_chunks)
            self._pending_chunks = None

    async def retrieve(
        self,
        query: str,
        top_k: Optional[int] = None,
    ) -> ImprovedRetrievalResult:
        """Run retrieval with configured improvements."""
        start_time = time.time()
        k = top_k or self.top_k

        # Query preprocessing
        processed_query = preprocess_query(query, expand=self.use_query_expansion)

        # Retrieval
        if self.use_hybrid:
            await self._ensure_bm25()
            raw_chunks = await self._hybrid.retrieve(
                processed_query, top_k=self.search_k, search_k=self.search_k
            )
            method = "hybrid"
        else:
            query_embedding = await self.embedding_service.embed_query(processed_query)
            search_results = await self.vector_store.search(
                query_embedding=query_embedding,
                top_k=self.search_k,
            )
            raw_chunks = [self._result_to_dict(r) for r in search_results]
            method = "dense"

        # Reranking
        chunks = await self._reranker.rerank(processed_query, raw_chunks, top_n=k)

        retrieval_time = (time.time() - start_time) * 1000

        return ImprovedRetrievalResult(
            chunks=chunks,
            query=query,
            processed_query=processed_query,
            total_results=len(chunks),
            retrieval_time_ms=retrieval_time,
            method=method,
        )

    def _result_to_dict(self, result: SearchResult) -> dict:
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
