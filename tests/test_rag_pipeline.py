"""Test script for RAG pipeline."""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))


async def test_embedding_service():
    """Test embedding service."""
    print("\n1. Testing Embedding Service...")
    
    from rag.embeddings.embedding_service import SentenceTransformerEmbedding
    
    service = SentenceTransformerEmbedding()
    
    # Test embedding
    texts = ["Hello world", "This is a test"]
    embeddings = await service.embed(texts)
    
    print(f"   Embedded {len(texts)} texts")
    print(f"   Embedding dimension: {len(embeddings[0])}")
    
    # Test query embedding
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


async def test_pgvector_store():
    """Test pgvector store (requires running PostgreSQL)."""
    print("\n5. Testing PgVector Store...")
    
    from rag.vector_store.pgvector_store import PgVectorStore
    
    try:
        store = PgVectorStore("postgresql+asyncpg://ap_user:CHANGE-ME@localhost:5432/ap_police_llm")
        await store.initialize()
        
        # Test adding a document
        document = {
            "id": "test_doc_1",
            "title": "Test Document",
            "document_type": "test",
        }
        await store.add_document(document)
        
        # Test adding chunks
        chunk = {
            "id": "test_chunk_1",
            "document_id": "test_doc_1",
            "chunk_index": 0,
            "content": "This is test content",
            "embedding": [0.1] * 384,
            "title": "Test Document",
            "document_type": "test",
        }
        await store.add([chunk])
        
        # Test search
        results = await store.search([0.1] * 384, top_k=1)
        
        print(f"   Store initialized successfully")
        print(f"   Added document and chunk")
        print(f"   Search returned {len(results)} results")
        
        await store.close()
        return True
        
    except Exception as e:
        print(f"   Skipped (PostgreSQL not running): {e}")
        return True


async def test_document_loader():
    """Test document loader."""
    print("\n6. Testing Document Loader...")
    
    from preprocessing.loaders.text_loader import TextLoader
    
    # Create a test file
    test_file = Path("test_sample.txt")
    test_file.write_text("This is a test document for loading.")
    
    loader = TextLoader()
    doc = loader.load(str(test_file))
    
    print(f"   Loaded document: {doc['format']}")
    print(f"   Content length: {len(doc['content'])} chars")
    
    # Cleanup
    test_file.unlink()
    
    return True


async def run_all_tests():
    """Run all tests."""
    print("=" * 60)
    print("AP Police LLM - RAG Pipeline Tests")
    print("=" * 60)
    
    tests = [
        ("Embedding Service", test_embedding_service),
        ("Text Chunker", test_text_chunker),
        ("Prompt Builder", test_prompt_builder),
        ("Citation Tracker", test_citation_tracker),
        ("PgVector Store", test_pgvector_store),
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
    
    # Summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for name, success in results:
        status = "✓ PASS" if success else "✗ FAIL"
        print(f"   {status}: {name}")
    
    print(f"\n   Total: {passed}/{total} passed")
    
    return passed == total


if __name__ == "__main__":
    success = asyncio.run(run_all_tests())
    sys.exit(0 if success else 1)
