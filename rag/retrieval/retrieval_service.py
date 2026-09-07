"""Retrieval service for RAG."""

from dataclasses import dataclass
from typing import Optional
import time

from rag.embeddings.embedding_service import EmbeddingService
from rag.vector_store.pgvector_store import PgVectorStore, SearchResult
from rag.reranking.reranker import Reranker, NoopReranker


@dataclass
class RetrievalResult:
    """Result from retrieval service."""

    chunks: list[dict]
    query: str
    total_results: int
    retrieval_time_ms: float
    query_embedding_time_ms: float = 0.0


class RetrievalService:
    """Service for retrieving relevant documents."""

    def __init__(
        self,
        embedding_service: EmbeddingService,
        vector_store: PgVectorStore,
        reranker: Optional[Reranker] = None,
        top_k: int = 5,
    ):
        """Initialize retrieval service.

        Args:
            embedding_service: Service for generating embeddings.
            vector_store: Vector store for searching.
            reranker: Optional reranker for results.
            top_k: Default number of results to return.
        """
        self.embedding_service = embedding_service
        self.vector_store = vector_store
        self.reranker = reranker or NoopReranker()
        self.top_k = top_k

    async def retrieve(
        self,
        query: str,
        top_k: Optional[int] = None,
        filters: Optional[dict] = None,
    ) -> RetrievalResult:
        """Retrieve relevant documents for a query.

        Args:
            query: User query.
            top_k: Number of results to return.
            filters: Optional metadata filters.

        Returns:
            RetrievalResult with chunks and metadata.
        """
        start_time = time.time()
        
        # Generate query embedding
        embedding_start = time.time()
        query_embedding = await self.embedding_service.embed_query(query)
        embedding_time = (time.time() - embedding_start) * 1000
        
        # Search vector store
        search_results = await self.vector_store.search(
            query_embedding=query_embedding,
            top_k=top_k or self.top_k,
            filters=filters,
        )
        
        # Convert to dictionaries
        chunks = []
        for result in search_results:
            chunk = {
                "id": result.chunk_id,
                "document_id": result.document_id,
                "content": result.content,
                "score": result.score,
                "title": result.title,
                "document_type": result.document_type,
                "page_number": result.page_number,
                "metadata": result.metadata,
            }
            chunks.append(chunk)
        
        # Apply reranking
        reranked_chunks = await self.reranker.rerank(query, chunks, top_k or self.top_k)
        
        retrieval_time = (time.time() - start_time) * 1000
        
        return RetrievalResult(
            chunks=reranked_chunks,
            query=query,
            total_results=len(reranked_chunks),
            retrieval_time_ms=retrieval_time,
            query_embedding_time_ms=embedding_time,
        )
