"""Tests for RAG pipeline, LLM providers, and copilot API."""

import pytest
from pathlib import Path
import sys
import os

sys.path.insert(0, str(Path(__file__).parent.parent))


class TestTextChunker:
    """Tests for text chunker."""

    def test_chunk_text(self):
        from rag.chunking.text_chunker import RAGTextChunker

        chunker = RAGTextChunker(chunk_size=100, chunk_overlap=10)
        text = "This is a test document. " * 20

        chunks = chunker.chunk(text, document_id="test_doc")

        assert len(chunks) > 0
        assert all(chunk.document_id == "test_doc" for chunk in chunks)

    def test_chunk_empty_text(self):
        from rag.chunking.text_chunker import RAGTextChunker

        chunker = RAGTextChunker()
        chunks = chunker.chunk("", document_id="test_doc")
        assert len(chunks) == 0

    def test_chunk_metadata(self):
        from rag.chunking.text_chunker import RAGTextChunker

        chunker = RAGTextChunker()
        text = "Test content"
        metadata = {"title": "Test"}

        chunks = chunker.chunk(text, document_id="test_doc", metadata=metadata)

        assert len(chunks) == 1
        assert chunks[0].metadata == metadata


class TestPromptBuilder:
    """Tests for prompt builder."""

    def test_build_prompt(self):
        from rag.generation.prompt_builder import PromptBuilder

        builder = PromptBuilder()
        chunks = [
            {
                "content": "FIR is First Information Report",
                "title": "SOP Manual",
                "document_type": "SOP",
                "page_number": 5,
            }
        ]

        prompt = builder.build("What is an FIR?", chunks)

        assert "FIR" in prompt
        assert "[Source 1]" in prompt
        assert "SOP Manual" in prompt

    def test_grounding_instructions(self):
        from rag.generation.prompt_builder import PromptBuilder

        builder = PromptBuilder()
        prompt = builder.build("Test", [])

        assert "DO NOT invent" in prompt
        assert "ALWAYS cite" in prompt


class TestCitationTracker:
    """Tests for citation tracker."""

    def test_add_citation(self):
        from rag.citations.citation_tracker import CitationTracker

        tracker = CitationTracker()
        chunk = {
            "id": "chunk_1",
            "document_id": "doc_1",
            "title": "Test Doc",
            "document_type": "SOP",
            "content": "Test content",
        }

        tracker.add_citation(chunk, 0.95)
        assert len(tracker.get_citations()) == 1

    def test_format_citations(self):
        from rag.citations.citation_tracker import CitationTracker

        tracker = CitationTracker()
        chunk = {
            "id": "chunk_1",
            "document_id": "doc_1",
            "title": "Test Doc",
            "document_type": "SOP",
            "page_number": 10,
        }

        tracker.add_citation(chunk)
        formatted = tracker.format_citations()

        assert "Sources:" in formatted
        assert "Test Doc" in formatted
        assert "page 10" in formatted

    def test_to_dict(self):
        from rag.citations.citation_tracker import CitationTracker

        tracker = CitationTracker()
        chunk = {
            "id": "chunk_1",
            "document_id": "doc_1",
            "title": "Test Doc",
            "document_type": "SOP",
        }

        tracker.add_citation(chunk)
        result = tracker.to_dict()

        assert len(result) == 1
        assert result[0]["title"] == "Test Doc"


class TestDocumentLoader:
    """Tests for document loaders."""

    def test_text_loader(self):
        from preprocessing.loaders.text_loader import TextLoader

        test_file = Path("test_load.txt")
        test_file.write_text("Test content for loading")

        loader = TextLoader()
        doc = loader.load(str(test_file))

        assert doc["content"] == "Test content for loading"
        assert doc["format"] == "text"

        test_file.unlink()

    def test_supported_formats(self):
        from preprocessing.loaders.text_loader import TextLoader

        loader = TextLoader()
        formats = loader.supported_formats()

        assert "txt" in formats
        assert "md" in formats


class TestTextCleaner:
    """Tests for text cleaner."""

    def test_clean_text(self):
        from preprocessing.cleaning.text_cleaner import DefaultTextCleaner

        cleaner = DefaultTextCleaner()
        text = "Hello   world  \x00test"

        cleaned = cleaner.clean(text)

        assert "\x00" not in cleaned
        assert "  " not in cleaned

    def test_empty_text(self):
        from preprocessing.cleaning.text_cleaner import DefaultTextCleaner

        cleaner = DefaultTextCleaner()
        assert cleaner.clean("") == ""


class TestMockLLMProvider:
    """Tests for mock LLM provider."""

    def test_generate(self):
        from backend.app.llm.provider import MockLLMProvider

        provider = MockLLMProvider(response="Test response")

        import asyncio
        response = asyncio.run(provider.generate("test"))

        assert response == "Test response"

    def test_count_tokens(self):
        from backend.app.llm.provider import MockLLMProvider

        provider = MockLLMProvider()
        count = provider.count_tokens("Hello world test")
        assert count == 3

    def test_model_info(self):
        from backend.app.llm.provider import MockLLMProvider

        provider = MockLLMProvider()
        info = provider.get_model_info()

        assert info["provider"] == "mock"
        assert info["loaded"] is True

    def test_is_loaded(self):
        from backend.app.llm.provider import MockLLMProvider

        provider = MockLLMProvider()
        assert provider.is_loaded() is True


class TestGroqLLMProvider:
    """Tests for Groq LLM provider (configuration only, no API call)."""

    def test_provider_initialization(self):
        from backend.app.llm.provider import GroqLLMProvider

        provider = GroqLLMProvider(
            model="llama-3.1-8b-instant",
            api_key="test-key",
        )

        assert provider.model == "llama-3.1-8b-instant"
        assert provider.is_loaded() is False

    def test_provider_defaults(self):
        from backend.app.llm.provider import GroqLLMProvider

        provider = GroqLLMProvider(api_key="test-key")

        assert provider.model == "llama-3.1-8b-instant"
        assert provider.max_new_tokens == 2048
        assert provider.temperature == 0.7
        assert provider.top_p == 0.9

    def test_model_info_before_load(self):
        from backend.app.llm.provider import GroqLLMProvider

        provider = GroqLLMProvider(api_key="test-key")

        info = provider.get_model_info()

        assert info["provider"] == "groq"
        assert info["model"] == "llama-3.1-8b-instant"
        assert info["loaded"] is False

    def test_missing_api_key_warns(self):
        from backend.app.llm.provider import GroqLLMProvider
        import os

        old = os.environ.pop("GROQ_API_KEY", None)
        try:
            provider = GroqLLMProvider()
            assert provider.api_key == ""
            assert provider.is_loaded() is False
        finally:
            if old is not None:
                os.environ["GROQ_API_KEY"] = old

    def test_custom_generation_settings(self):
        from backend.app.llm.provider import GroqLLMProvider

        provider = GroqLLMProvider(
            api_key="test-key",
            max_new_tokens=1024,
            temperature=0.5,
            top_p=0.95,
        )

        assert provider.max_new_tokens == 1024
        assert provider.temperature == 0.5
        assert provider.top_p == 0.95


class TestLLMProviderFactory:
    """Tests for LLM provider factory."""

    def test_create_mock_provider(self):
        from backend.app.llm.provider import create_llm_provider

        provider = create_llm_provider(provider_type="mock")
        assert provider.get_model_info()["provider"] == "mock"

    def test_create_groq_provider(self):
        from backend.app.llm.provider import create_llm_provider

        provider = create_llm_provider(provider_type="groq")
        assert provider.get_model_info()["provider"] == "groq"

    def test_factory_uses_env_defaults(self):
        from backend.app.llm.provider import create_llm_provider

        provider = create_llm_provider()
        assert provider is not None


class TestNoopReranker:
    """Tests for noop reranker."""

    def test_rerank_returns_chunks(self):
        from rag.reranking.reranker import NoopReranker
        import asyncio

        reranker = NoopReranker()
        chunks = [{"id": "1"}, {"id": "2"}, {"id": "3"}]

        result = asyncio.run(reranker.rerank("query", chunks, top_n=2))

        assert len(result) == 2
        assert result[0]["id"] == "1"


class TestFaissVectorStore:
    """Tests for FAISS vector store (demo)."""

    def test_store_initialization(self):
        from rag.vector_store.faiss_store import FaissVectorStore
        import tempfile

        with tempfile.TemporaryDirectory() as tmpdir:
            store = FaissVectorStore(index_dir=tmpdir, dimension=384)
            store._ensure_index()
            assert store.chunk_count() == 0

    def test_add_and_search(self):
        from rag.vector_store.faiss_store import FaissVectorStore
        import asyncio
        import tempfile
        import numpy as np

        with tempfile.TemporaryDirectory() as tmpdir:
            store = FaissVectorStore(index_dir=tmpdir, dimension=4)

            chunks = [
                {
                    "id": "c1",
                    "document_id": "d1",
                    "content": "FIR is First Information Report",
                    "embedding": np.random.rand(4).tolist(),
                    "title": "SOP Manual",
                    "document_type": "SOP",
                },
                {
                    "id": "c2",
                    "document_id": "d1",
                    "content": "Section 154 of CrPC deals with FIR",
                    "embedding": np.random.rand(4).tolist(),
                    "title": "SOP Manual",
                    "document_type": "SOP",
                },
            ]

            asyncio.run(store.add(chunks))
            assert store.chunk_count() == 2

            query_emb = np.random.rand(4).tolist()
            results = asyncio.run(store.search(query_emb, top_k=2))

            assert len(results) <= 2
            assert all(r.chunk_id in ["c1", "c2"] for r in results)


class TestIngestionPipeline:
    """Tests for ingestion pipeline."""

    def test_pipeline_initialization(self):
        from rag.ingestion.pipeline import DocumentIngestionPipeline

        pipeline = DocumentIngestionPipeline()

        assert pipeline.embedding_service is not None
        assert pipeline.chunker is not None
        assert pipeline.cleaner is not None

    def test_get_loader(self):
        from rag.ingestion.pipeline import DocumentIngestionPipeline

        pipeline = DocumentIngestionPipeline()

        assert pipeline._get_loader("test.pdf") is not None
        assert pipeline._get_loader("test.docx") is not None
        assert pipeline._get_loader("test.txt") is not None
        assert pipeline._get_loader("test.md") is not None
        assert pipeline._get_loader("test.xyz") is None
