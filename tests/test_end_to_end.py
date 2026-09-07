"""End-to-end test for the demo RAG pipeline with Groq.

No PostgreSQL, no Docker, no GPU needed.
Just: Groq API key + FAISS index built from data/public/.
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


async def test_rag_pipeline():
    """Test the complete RAG pipeline with Groq."""
    print("=" * 60)
    print("AP Police LLM - End-to-End Demo Test")
    print("=" * 60)

    test_questions = [
        "What is an FIR?",
        "What does the sample SOP say about reporting an incident?",
        "What information is required according to the sample document?",
    ]

    try:
        from rag.retrieval.retrieval_service import RetrievalService
        from rag.embeddings.embedding_service import SentenceTransformerEmbedding
        from rag.vector_store.faiss_store import FaissVectorStore
        from rag.generation.prompt_builder import PromptBuilder
        from rag.citations.citation_tracker import CitationTracker
        from backend.app.llm.provider import create_llm_provider
        from backend.app.core.config import settings

        print("\n1. Initializing services...")
        embedding_service = SentenceTransformerEmbedding()
        vector_store = FaissVectorStore(index_dir=settings.DEMO_INDEX_DIR)
        retrieval_service = RetrievalService(
            embedding_service=embedding_service,
            vector_store=vector_store,
        )
        prompt_builder = PromptBuilder()
        llm_provider = create_llm_provider(provider_type=settings.LLM_PROVIDER)

        print(f"   Provider: {type(llm_provider).__name__}")
        print(f"   Model: {settings.GROQ_MODEL}")
        print(f"   Indexed chunks: {vector_store.chunk_count()}")

        print("\n2. Testing retrieval + generation...")
        for i, question in enumerate(test_questions, 1):
            print(f"\n   Question {i}: {question}")

            retrieval_result = await retrieval_service.retrieve(
                query=question,
                top_k=5,
            )

            print(f"   Retrieved {len(retrieval_result.chunks)} chunks")

            citation_tracker = CitationTracker()
            for chunk in retrieval_result.chunks:
                citation_tracker.add_citation(chunk, chunk.get("score", 0.0))

            prompt = prompt_builder.build(
                query=question,
                context_chunks=retrieval_result.chunks,
                language="en",
            )

            print(f"   Prompt length: {len(prompt)} chars")

            if settings.GROQ_API_KEY and settings.GROQ_API_KEY != "your-groq-api-key-here":
                print("   Generating response via Groq...")
                response_text = await llm_provider.generate(
                    prompt,
                    max_tokens=settings.MAX_NEW_TOKENS,
                    temperature=settings.TEMPERATURE,
                    top_p=settings.TOP_P,
                )
                print(f"   Response: {response_text[:200]}...")
            else:
                print("   [SKIP] No Groq API key — skipping live generation")

            citations = citation_tracker.get_citations()
            print(f"   Citations: {len(citations)}")

        print("\n3. Testing model info...")
        model_info = llm_provider.get_model_info()
        for key, value in model_info.items():
            print(f"   {key}: {value}")

        print("\n" + "=" * 60)
        print("End-to-end demo test completed successfully!")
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
