"""End-to-end test script for AP Police LLM.

This script tests the complete RAG pipeline with the real LLM.
Run after:
1. Starting PostgreSQL: docker-compose -f deployment/compose/docker-compose.yml up -d
2. Ingesting documents: python -m rag.ingestion.ingest --input data/public/ --initialize-db
3. Starting backend: python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

Usage:
    python tests/test_end_to_end.py
"""

import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


async def test_rag_pipeline():
    """Test the complete RAG pipeline."""
    print("=" * 60)
    print("AP Police LLM - End-to-End Test")
    print("=" * 60)

    # Test questions
    test_questions = [
        "What is an FIR?",
        "What does the sample SOP say about reporting an incident?",
        "What information is required according to the sample document?",
    ]

    try:
        # Import components
        from rag.retrieval.retrieval_service import RetrievalService
        from rag.embeddings.embedding_service import SentenceTransformerEmbedding
        from rag.vector_store.pgvector_store import PgVectorStore
        from rag.generation.prompt_builder import PromptBuilder
        from rag.citations.citation_tracker import CitationTracker
        from backend.app.llm.provider import create_llm_provider
        from backend.app.core.config import settings

        print("\n1. Initializing services...")
        embedding_service = SentenceTransformerEmbedding()
        vector_store = PgVectorStore(settings.database_url)
        retrieval_service = RetrievalService(
            embedding_service=embedding_service,
            vector_store=vector_store
        )
        prompt_builder = PromptBuilder()
        llm_provider = create_llm_provider(
            provider_type=settings.LLM_PROVIDER,
            model_name=settings.LLM_MODEL,
            device=settings.LLM_DEVICE,
        )

        print(f"   Provider: {type(llm_provider).__name__}")
        print(f"   Model: {settings.LLM_MODEL}")

        print("\n2. Testing retrieval...")
        for i, question in enumerate(test_questions, 1):
            print(f"\n   Question {i}: {question}")

            # Retrieve relevant chunks
            retrieval_result = await retrieval_service.retrieve(
                query=question,
                top_k=5,
            )

            print(f"   Retrieved {len(retrieval_result.chunks)} chunks")

            # Track citations
            citation_tracker = CitationTracker()
            for chunk in retrieval_result.chunks:
                citation_tracker.add_citation(chunk, chunk.get("score", 0.0))

            # Build prompt
            prompt = prompt_builder.build(
                query=question,
                context_chunks=retrieval_result.chunks,
                language="en",
            )

            print(f"   Prompt length: {len(prompt)} chars")

            # Generate response
            print(f"   Generating response...")
            response_text = await llm_provider.generate(
                prompt,
                max_tokens=settings.MAX_NEW_TOKENS,
                temperature=settings.TEMPERATURE,
                top_p=settings.TOP_P,
            )

            print(f"   Response: {response_text[:200]}...")

            # Format sources
            citations = citation_tracker.get_citations()
            print(f"   Citations: {len(citations)}")

        print("\n3. Testing model info...")
        model_info = llm_provider.get_model_info()
        for key, value in model_info.items():
            print(f"   {key}: {value}")

        print("\n" + "=" * 60)
        print("End-to-end test completed successfully!")
        print("=" * 60)

        return True

    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = asyncio.run(test_rag_pipeline())
    sys.exit(0 if success else 1)
