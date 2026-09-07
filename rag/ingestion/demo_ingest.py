"""Demo ingestion: build FAISS index from data/public/ documents.

No PostgreSQL, no Docker needed. Run once:
    python -m rag.ingestion.demo_ingest
"""

import asyncio
import sys
import os
import uuid
import logging
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from rag.embeddings.embedding_service import SentenceTransformerEmbedding
from rag.vector_store.faiss_store import FaissVectorStore

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")


def _load_text_files(data_dir: str) -> list[dict]:
    """Load all .txt files from data_dir."""
    docs = []
    data_path = Path(data_dir)
    if not data_path.exists():
        logger.error(f"Data directory not found: {data_dir}")
        return docs

    for txt_file in data_path.rglob("*.txt"):
        content = txt_file.read_text(encoding="utf-8", errors="replace")
        if content.strip():
            docs.append({
                "id": str(uuid.uuid4()),
                "title": txt_file.stem.replace("_", " ").title(),
                "document_type": "sop",
                "source": str(txt_file),
                "content": content,
            })
    return docs


def _chunk_text(text: str, chunk_size: int = 512, overlap: int = 64) -> list[str]:
    """Simple word-boundary chunking."""
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunk = " ".join(words[start:end])
        if chunk.strip():
            chunks.append(chunk)
        start = end - overlap
        if start + overlap >= len(words):
            break
    return chunks


async def ingest(data_dir: str = "data/public", index_dir: str = "demo_index"):
    """Ingest documents into FAISS index."""
    logger.info(f"Loading documents from {data_dir}...")
    docs = _load_text_files(data_dir)
    if not docs:
        logger.error("No documents found. Nothing to ingest.")
        return

    logger.info(f"Loaded {len(docs)} documents")

    logger.info("Loading embedding model...")
    embedding_service = SentenceTransformerEmbedding()

    logger.info("Chunking documents...")
    all_chunks = []
    for doc in docs:
        chunks = _chunk_text(doc["content"])
        for i, chunk_text in enumerate(chunks):
            all_chunks.append({
                "id": str(uuid.uuid4()),
                "document_id": doc["id"],
                "chunk_index": i,
                "content": chunk_text,
                "title": doc["title"],
                "document_type": doc["document_type"],
                "source": doc["source"],
            })

    logger.info(f"Created {len(all_chunks)} chunks")

    logger.info("Generating embeddings...")
    texts = [c["content"] for c in all_chunks]
    embeddings = await embedding_service.embed(texts)

    for chunk, emb in zip(all_chunks, embeddings):
        chunk["embedding"] = emb

    logger.info("Building FAISS index...")
    store = FaissVectorStore(index_dir=index_dir)
    await store.add(all_chunks)

    logger.info(f"Done! Index saved to {index_dir}/ ({len(all_chunks)} chunks)")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Demo: build FAISS index from data/public/")
    parser.add_argument("--input", default="data/public", help="Input data directory")
    parser.add_argument("--index-dir", default="demo_index", help="Output index directory")
    args = parser.parse_args()

    asyncio.run(ingest(data_dir=args.input, index_dir=args.index_dir))
