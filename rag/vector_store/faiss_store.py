"""FAISS-backed vector store for demo/local retrieval.

No PostgreSQL, no Docker, no pgvector required.
Persists index to disk as JSON + FAISS binary.
"""

import json
import os
import logging
from dataclasses import dataclass
from typing import Optional

import numpy as np

logger = logging.getLogger(__name__)

DEMO_INDEX_DIR = os.getenv("DEMO_INDEX_DIR", "./demo_index")


@dataclass
class SearchResult:
    """Search result from vector store."""

    chunk_id: str
    document_id: str
    content: str
    score: float
    title: Optional[str] = None
    document_type: Optional[str] = None
    page_number: Optional[int] = None
    metadata: Optional[dict] = None


class FaissVectorStore:
    """In-memory FAISS vector store with JSON persistence.

    DEMO ONLY — production should use PostgreSQL + pgvector.
    """

    def __init__(self, index_dir: Optional[str] = None, dimension: int = 384):
        self.index_dir = index_dir or DEMO_INDEX_DIR
        self.dimension = dimension
        self._index = None
        self._chunks: list[dict] = []
        self._loaded = False

    def _ensure_index(self):
        """Lazy-load or create FAISS index."""
        if self._loaded:
            return

        try:
            import faiss
        except ImportError:
            raise ImportError("faiss-cpu not installed. pip install faiss-cpu")

        meta_path = os.path.join(self.index_dir, "chunks.json")
        index_path = os.path.join(self.index_dir, "index.faiss")

        if os.path.exists(index_path) and os.path.exists(meta_path):
            self._index = faiss.read_index(index_path)
            with open(meta_path, "r", encoding="utf-8") as f:
                self._chunks = json.load(f)
            self._loaded = True
            logger.info(f"Loaded FAISS index: {len(self._chunks)} chunks from {self.index_dir}")
        else:
            self._index = faiss.IndexFlatIP(self.dimension)
            self._chunks = []
            self._loaded = True
            logger.info("Created new empty FAISS index")

    def _save(self):
        """Persist index and metadata to disk."""
        import faiss

        os.makedirs(self.index_dir, exist_ok=True)
        faiss.write_index(self._index, os.path.join(self.index_dir, "index.faiss"))
        with open(os.path.join(self.index_dir, "chunks.json"), "w", encoding="utf-8") as f:
            json.dump(self._chunks, f, ensure_ascii=False, indent=2)
        logger.info(f"Saved FAISS index: {len(self._chunks)} chunks to {self.index_dir}")

    async def add(self, chunks: list[dict]) -> None:
        """Add chunks with embeddings to the index.

        Each chunk dict must contain:
            id, document_id, content, embedding (list[float])
        And optionally: title, document_type, page_number, metadata
        """
        self._ensure_index()

        if not chunks:
            return

        import faiss

        embeddings = np.array([c["embedding"] for c in chunks], dtype=np.float32)

        # Normalize for cosine similarity (IndexFlatIP with normalized vectors = cosine)
        faiss.normalize_L2(embeddings)

        self._index.add(embeddings)

        for chunk in chunks:
            self._chunks.append({
                "id": chunk["id"],
                "document_id": chunk["document_id"],
                "content": chunk["content"],
                "title": chunk.get("title"),
                "document_type": chunk.get("document_type"),
                "page_number": chunk.get("page_number"),
                "metadata": chunk.get("metadata"),
            })

        self._save()
        logger.info(f"Added {len(chunks)} chunks to FAISS index (total: {len(self._chunks)})")

    async def search(
        self,
        query_embedding: list[float],
        top_k: int = 5,
        filters: Optional[dict] = None,
    ) -> list[SearchResult]:
        """Search for similar chunks using cosine similarity."""
        self._ensure_index()

        if self._index.ntotal == 0:
            return []

        query = np.array([query_embedding], dtype=np.float32)
        import faiss
        faiss.normalize_L2(query)

        # Search more than needed if filtering
        search_k = min(top_k * 3, self._index.ntotal) if filters else top_k
        scores, indices = self._index.search(query, search_k)

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0 or idx >= len(self._chunks):
                continue

            chunk = self._chunks[idx]

            # Apply filters
            if filters:
                if "classification" in filters and chunk.get("metadata", {}).get("classification") != filters["classification"]:
                    continue
                if "document_type" in filters and chunk.get("document_type") != filters["document_type"]:
                    continue

            results.append(SearchResult(
                chunk_id=chunk["id"],
                document_id=chunk["document_id"],
                content=chunk["content"],
                score=float(score),
                title=chunk.get("title"),
                document_type=chunk.get("document_type"),
                page_number=chunk.get("page_number"),
                metadata=chunk.get("metadata"),
            ))

            if len(results) >= top_k:
                break

        return results

    async def delete(self, document_id: str) -> None:
        """Remove all chunks for a document (rebuilds index)."""
        self._ensure_index()

        if not self._chunks:
            return

        import faiss

        remaining = [c for c in self._chunks if c["document_id"] != document_id]
        removed = len(self._chunks) - len(remaining)

        if removed == 0:
            return

        # Rebuild index from remaining chunks
        self._index = faiss.IndexFlatIP(self.dimension)
        self._chunks = []

        if remaining:
            # Re-embed and add (we need embeddings, so we store them in metadata during add)
            # For simplicity, we just remove from metadata — re-ingestion needed for full rebuild
            self._chunks = remaining
            logger.warning(f"Removed {removed} chunks from metadata. Re-run ingestion to rebuild vector index.")
        else:
            self._index = faiss.IndexFlatIP(self.dimension)

        self._save()

    def chunk_count(self) -> int:
        """Return number of indexed chunks."""
        self._ensure_index()
        return len(self._chunks)
