"""RAG pipeline tests (demo mode — FAISS, no PostgreSQL)."""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))


async def test_embedding_service():
    """Test embedding service."""
    print("\n1. Testing Embedding Service...")

    from rag.embeddings.embedding_service import SentenceTransformerEmbedding

    service = SentenceTransformerEmbedding()

    texts = ["Hello world", "This is a test"]
    embeddings = await service.embed(texts)

    print(f"   Embedded {len(texts)} texts")
    print(f"   Embedding dimension: {len(embeddings[0])}")

    query_embedding = await service.embed_query("What is an FIR?")
    print(f"   Query embedding dimension: {len(query_embedding)}")

    return True


async def test_text_chunker():
    """Test text chunker."""
    print("\n2. Testing Text Chunker...")

    from rag.chunking.text_chunker import RAGTextChunker

    chunker = RAGTextChunker(chunk_size=200, chunk_overlap=20)

    text = """
    This is a sample document for testing chunking.
    It contains multiple sentences and paragraphs.

    The chunker should split this text into appropriate chunks
    while preserving meaningful boundaries.

    Each chunk should have metadata attached for tracking.
    """

    chunks = chunker.chunk(text, document_id="test_doc", metadata={"title": "Test Document"})

    print(f"   Created {len(chunks)} chunks")
    for i, chunk in enumerate(chunks):
        print(f"   Chunk {i}: {len(chunk.text)} chars")

    return True


async def test_prompt_builder():
    """Test prompt builder."""
    print("\n3. Testing Prompt Builder...")

    from rag.generation.prompt_builder import PromptBuilder

    builder = PromptBuilder()

    chunks = [
        {
            "content": "An FIR is a First Information Report filed when a cognizable offense occurs.",
            "title": "AP Police SOP",
            "document_type": "SOP",
            "page_number": 5,
        }
    ]

    prompt = builder.build("What is an FIR?", chunks)

    print(f"   Generated prompt: {len(prompt)} chars")
    print(f"   Contains citation: {'[Source 1]' in prompt}")

    return True


async def test_citation_tracker():
    """Test citation tracker."""
    print("\n4. Testing Citation Tracker...")

    from rag.citations.citation_tracker import CitationTracker

    tracker = CitationTracker()

    chunk = {
        "id": "chunk_1",
        "document_id": "doc_1",
        "title": "Test Document",
        "document_type": "SOP",
        "content": "Test content",
        "page_number": 10,
    }

    tracker.add_citation(chunk, 0.95)

    citations = tracker.get_citations()
    formatted = tracker.format_citations()

    print(f"   Added {len(citations)} citation")
    print(f"   Formatted: {formatted}")

    return True


async def test_faiss_store():
    """Test FAISS store (no PostgreSQL needed)."""
    print("\n5. Testing FAISS Vector Store...")

    from rag.vector_store.faiss_store import FaissVectorStore
    import tempfile
    import numpy as np

    with tempfile.TemporaryDirectory() as tmpdir:
        store = FaissVectorStore(index_dir=tmpdir, dimension=4)

        chunks = [
            {
                "id": "test_chunk_1",
                "document_id": "test_doc_1",
                "content": "This is test content about FIR",
                "embedding": np.random.rand(4).tolist(),
                "title": "Test Document",
                "document_type": "test",
            }
        ]

        await store.add(chunks)
        assert store.chunk_count() == 1

        results = await store.search(np.random.rand(4).tolist(), top_k=1)
        assert len(results) == 1

        print(f"   FAISS store initialized")
        print(f"   Added 1 chunk, search returned {len(results)} results")

    return True


async def test_document_loader():
    """Test document loader."""
    print("\n6. Testing Document Loader...")

    from preprocessing.loaders.text_loader import TextLoader

    test_file = Path("test_sample.txt")
    test_file.write_text("This is a test document for loading.")

    loader = TextLoader()
    doc = loader.load(str(test_file))

    print(f"   Loaded document: {doc['format']}")
    print(f"   Content length: {len(doc['content'])} chars")

    test_file.unlink()

    return True


async def run_all_tests():
    """Run all tests."""
    print("=" * 60)
    print("AP Police LLM - RAG Pipeline Tests (Demo Mode)")
    print("=" * 60)

    tests = [
        ("Embedding Service", test_embedding_service),
        ("Text Chunker", test_text_chunker),
        ("Prompt Builder", test_prompt_builder),
        ("Citation Tracker", test_citation_tracker),
        ("FAISS Vector Store", test_faiss_store),
        ("Document Loader", test_document_loader),
    ]

    results = []

    for name, test_func in tests:
        try:
            success = await test_func()
            results.append((name, success))
        except Exception as e:
            print(f"   ERROR: {e}")
            results.append((name, False))

    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)

    passed = sum(1 for _, success in results if success)
    total = len(results)

    for name, success in results:
        status = "PASS" if success else "FAIL"
        print(f"   {status}: {name}")

    print(f"\n   Total: {passed}/{total} passed")

    return passed == total


if __name__ == "__main__":
    success = asyncio.run(run_all_tests())
    sys.exit(0 if success else 1)
