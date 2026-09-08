"""Crime/case document ingestion into a separate FAISS index.

Supports PDF, DOCX, TXT formats.
No PostgreSQL, no Docker. Run once:
    python -m rag.ingestion.crime_demo_ingest
    python -m rag.ingestion.crime_demo_ingest --input "CRIME AND POLICE DOCUMENTS"

SECURITY: Real confidential police case records must NOT be uploaded
to external APIs (Groq, OpenAI, etc.) without organizational approval.
This script is for demo/evaluation purposes only.
"""

import asyncio
import hashlib
import sys
import os
import uuid
import logging
import argparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from rag.embeddings.embedding_service import SentenceTransformerEmbedding
from rag.vector_store.faiss_store import FaissVectorStore
from backend.app.core.config import settings

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")

SOURCE_CATEGORY = "crime_case_demo"


def _file_hash(file_path: str) -> str:
    """Calculate SHA256 hash of file."""
    sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        for block in iter(lambda: f.read(4096), b""):
            sha256.update(block)
    return sha256.hexdigest()[:12]


def _load_pdf(file_path: str) -> list[dict]:
    """Load PDF, returning one page per entry."""
    try:
        import pymupdf
        doc = pymupdf.open(file_path)
        pages = []
        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text()
            if text.strip():
                pages.append({
                    "page_number": page_num + 1,
                    "content": text.strip(),
                })
        doc.close()
        return pages
    except ImportError:
        logger.warning(f"pymupdf not installed, skipping PDF: {file_path}")
        return []
    except Exception as e:
        logger.warning(f"Failed to load PDF {file_path}: {e}")
        return []


def _load_docx(file_path: str) -> list[dict]:
    """Load DOCX file."""
    try:
        from docx import Document
        doc = Document(file_path)
        full_text = "\n\n".join(p.text for p in doc.paragraphs if p.text.strip())
        if full_text.strip():
            return [{"page_number": 1, "content": full_text}]
        return []
    except ImportError:
        logger.warning(f"python-docx not installed, skipping DOCX: {file_path}")
        return []
    except Exception as e:
        logger.warning(f"Failed to load DOCX {file_path}: {e}")
        return []


def _load_text(file_path: str) -> list[dict]:
    """Load TXT/MD file."""
    try:
        content = Path(file_path).read_text(encoding="utf-8", errors="replace")
        if content.strip():
            return [{"page_number": 1, "content": content}]
        return []
    except Exception as e:
        logger.warning(f"Failed to load text {file_path}: {e}")
        return []


def _chunk_text(text: str, chunk_size: int = 512, overlap: int = 64) -> list[str]:
    """Word-boundary chunking."""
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


def _load_documents(data_dir: str) -> list[dict]:
    """Recursively load all supported documents from data_dir.

    Returns list of dicts with keys: id, title, file_path, source_category, pages
    No document content is logged.
    """
    docs = []
    data_path = Path(data_dir)
    if not data_path.exists():
        logger.error(f"Directory not found: {data_dir}")
        return docs

    supported = {".pdf", ".docx", ".txt", ".md"}
    loaded_files = 0

    for file_path in sorted(data_path.rglob("*")):
        if file_path.suffix.lower() not in supported:
            continue
        if not file_path.is_file():
            continue

        ext = file_path.suffix.lower()
        rel_path = file_path.relative_to(data_path)
        doc_id = _file_hash(str(file_path))

        # Extract title from filename
        title = file_path.stem.replace("_", " ").replace("-", " ").title()

        # Load pages based on format
        pages = []
        if ext == ".pdf":
            pages = _load_pdf(str(file_path))
        elif ext == ".docx":
            pages = _load_docx(str(file_path))
        elif ext in (".txt", ".md"):
            pages = _load_text(str(file_path))

        if pages:
            docs.append({
                "id": doc_id,
                "title": title,
                "file_path": str(rel_path),
                "source_category": SOURCE_CATEGORY,
                "pages": pages,
            })
            loaded_files += 1

    logger.info(f"Loaded {loaded_files} documents from {data_dir}")
    return docs


async def ingest(data_dir: str, index_dir: str, chunk_size: int = 512, chunk_overlap: int = 64):
    """Ingest crime/case documents into a separate FAISS index."""
    logger.info(f"Ingesting crime documents from: {data_dir}")
    logger.info(f"Index output: {index_dir}")

    docs = _load_documents(data_dir)
    if not docs:
        logger.error("No documents found. Nothing to ingest.")
        return

    logger.info("Loading embedding model...")
    embedding_service = SentenceTransformerEmbedding()

    logger.info("Chunking documents...")
    all_chunks = []
    for doc in docs:
        for page in doc["pages"]:
            page_text = page["content"]
            page_num = page["page_number"]
            chunks = _chunk_text(page_text, chunk_size=chunk_size, overlap=chunk_overlap)
            for i, chunk_text in enumerate(chunks):
                all_chunks.append({
                    "id": str(uuid.uuid4()),
                    "document_id": doc["id"],
                    "chunk_index": i,
                    "content": chunk_text,
                    "title": doc["title"],
                    "document_type": "crime_case",
                    "page_number": page_num,
                    "source_category": doc["source_category"],
                    "file_path": doc["file_path"],
                    "metadata": {
                        "source_category": doc["source_category"],
                        "file_path": doc["file_path"],
                    },
                })

    logger.info(f"Created {len(all_chunks)} chunks from {len(docs)} documents")

    logger.info("Generating embeddings...")
    texts = [c["content"] for c in all_chunks]
    embeddings = await embedding_service.embed(texts)

    for chunk, emb in zip(all_chunks, embeddings):
        chunk["embedding"] = emb

    logger.info("Building FAISS index...")
    store = FaissVectorStore(index_dir=index_dir, dimension=settings.EMBEDDING_DIMENSION)
    await store.add(all_chunks)

    # Summary (no document content logged)
    doc_titles = [d["title"] for d in docs]
    logger.info(f"\n{'='*60}")
    logger.info(f"Ingestion complete:")
    logger.info(f"  Documents: {len(docs)}")
    logger.info(f"  Chunks:    {len(all_chunks)}")
    logger.info(f"  Index:     {index_dir}/")
    logger.info(f"  Category:  {SOURCE_CATEGORY}")
    logger.info(f"\n  Documents indexed:")
    for title in doc_titles:
        logger.info(f"    - {title}")
    logger.info(f"{'='*60}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Ingest crime/case documents into FAISS index"
    )
    parser.add_argument(
        "--input",
        default="CRIME AND POLICE DOCUMENTS",
        help="Input directory containing crime documents",
    )
    parser.add_argument(
        "--index-dir",
        default="crime_demo_index",
        help="Output FAISS index directory",
    )
    parser.add_argument("--chunk-size", type=int, default=512)
    parser.add_argument("--chunk-overlap", type=int, default=64)
    args = parser.parse_args()

    asyncio.run(ingest(
        data_dir=args.input,
        index_dir=args.index_dir,
        chunk_size=args.chunk_size,
        chunk_overlap=args.chunk_overlap,
    ))
