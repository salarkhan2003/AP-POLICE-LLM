"""Build crime index with semantic/section-aware chunking.

Produces a new FAISS index at crime_demo_index_v2 using the
section-aware chunker. The old crime_demo_index is untouched.

Usage:
    python -m rag.ingestion.semantic_crime_ingest
"""

import asyncio
import sys
import os
import logging
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from rag.chunking.semantic_chunker import load_and_chunk_documents
from rag.embeddings.embedding_service import SentenceTransformerEmbedding
from rag.vector_store.faiss_store import FaissVectorStore
from backend.app.core.config import settings

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")


async def build_semantic_index(
    data_dir: str = None,
    index_dir: str = "./crime_demo_index_v2",
    max_words: int = 400,
    min_words: int = 80,
):
    data_dir = data_dir or settings.CRIME_DOCS_DIR
    logger.info(f"Building semantic index from: {data_dir}")
    logger.info(f"Output: {index_dir}")

    # Load and chunk
    chunks = load_and_chunk_documents(
        data_dir=data_dir,
        max_words=max_words,
        min_words=min_words,
    )
    if not chunks:
        logger.error("No chunks produced")
        return

    # Embed
    logger.info("Loading embedding model...")
    embedding_service = SentenceTransformerEmbedding()

    logger.info("Generating embeddings...")
    texts = [c["content"] for c in chunks]
    embeddings = await embedding_service.embed(texts)
    for chunk, emb in zip(chunks, embeddings):
        chunk["embedding"] = emb

    # Build FAISS index
    logger.info("Building FAISS index...")
    store = FaissVectorStore(index_dir=index_dir)
    await store.add(chunks)

    # Summary
    doc_counts = {}
    for c in chunks:
        t = c.get("title", "unknown")
        doc_counts[t] = doc_counts.get(t, 0) + 1

    logger.info(f"\n{'='*60}")
    logger.info(f"Semantic index built:")
    logger.info(f"  Documents: {len(doc_counts)}")
    logger.info(f"  Chunks:    {len(chunks)}")
    logger.info(f"  Index:     {index_dir}/")
    logger.info(f"\n  Chunks per document:")
    for title, count in sorted(doc_counts.items()):
        logger.info(f"    - {title}: {count} chunks")
    logger.info(f"{'='*60}")


if __name__ == "__main__":
    asyncio.run(build_semantic_index())
