"""Tests for the RAG pipeline and LLM providers."""

import pytest
from pathlib import Path
import sys
import os

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))


class TestTextChunker:
    """Tests for text chunker."""

    def test_chunk_text(self):
        """Test chunking text."""
        from rag.chunking.text_chunker import RAGTextChunker

        chunker = RAGTextChunker(chunk_size=100, chunk_overlap=10)
        text = "This is a test document. " * 20

        chunks = chunker.chunk(text, document_id="test_doc")

        assert len(chunks) > 0
        assert all(chunk.document_id == "test_doc" for chunk in chunks)

    def test_chunk_empty_text(self):
        """Test chunking empty text."""
        from rag.chunking.text_chunker import RAGTextChunker

        chunker = RAGTextChunker()

        chunks = chunker.chunk("", document_id="test_doc")

        assert len(chunks) == 0

    def test_chunk_metadata(self):
        """Test chunk metadata."""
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
        """Test building a prompt."""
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
        """Test that grounding instructions are included."""
        from rag.generation.prompt_builder import PromptBuilder

        builder = PromptBuilder()

        prompt = builder.build("Test", [])

        assert "DO NOT invent" in prompt
        assert "ALWAYS cite" in prompt


class TestCitationTracker:
    """Tests for citation tracker."""

    def test_add_citation(self):
        """Test adding a citation."""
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
        """Test formatting citations."""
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
        """Test converting to dictionary."""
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
        """Test text file loading."""
        from preprocessing.loaders.text_loader import TextLoader

        # Create test file
        test_file = Path("test_load.txt")
        test_file.write_text("Test content for loading")

        loader = TextLoader()
        doc = loader.load(str(test_file))

        assert doc["content"] == "Test content for loading"
        assert doc["format"] == "text"

        # Cleanup
        test_file.unlink()

    def test_supported_formats(self):
        """Test supported formats."""
        from preprocessing.loaders.text_loader import TextLoader

        loader = TextLoader()
        formats = loader.supported_formats()

        assert "txt" in formats
        assert "md" in formats


class TestTextCleaner:
    """Tests for text cleaner."""

    def test_clean_text(self):
        """Test text cleaning."""
        from preprocessing.cleaning.text_cleaner import DefaultTextCleaner

        cleaner = DefaultTextCleaner()
        text = "Hello   world  \x00test"

        cleaned = cleaner.clean(text)

        assert "\x00" not in cleaned
        assert "  " not in cleaned

    def test_empty_text(self):
        """Test cleaning empty text."""
        from preprocessing.cleaning.text_cleaner import DefaultTextCleaner

        cleaner = DefaultTextCleaner()

        assert cleaner.clean("") == ""


class TestMockLLMProvider:
    """Tests for mock LLM provider."""

    def test_generate(self):
        """Test mock generation."""
        from backend.app.llm.provider import MockLLMProvider

        provider = MockLLMProvider(response="Test response")

        import asyncio
        response = asyncio.run(provider.generate("test"))

        assert response == "Test response"

    def test_count_tokens(self):
        """Test token counting."""
        from backend.app.llm.provider import MockLLMProvider

        provider = MockLLMProvider()

        count = provider.count_tokens("Hello world test")

        assert count == 3

    def test_model_info(self):
        """Test model info."""
        from backend.app.llm.provider import MockLLMProvider

        provider = MockLLMProvider()

        info = provider.get_model_info()

        assert info["provider"] == "mock"
        assert info["loaded"] is True

    def test_is_loaded(self):
        """Test is_loaded returns True."""
        from backend.app.llm.provider import MockLLMProvider

        provider = MockLLMProvider()

        assert provider.is_loaded() is True


class TestHuggingFaceLLMProvider:
    """Tests for HuggingFace LLM provider (configuration only, no model download)."""

    def test_provider_initialization(self):
        """Test provider can be initialized without downloading model."""
        from backend.app.llm.provider import HuggingFaceLLMProvider

        provider = HuggingFaceLLMProvider(
            model_name="test-model",
            device="cpu",
        )

        assert provider.model_name == "test-model"
        assert provider.device == "cpu"
        assert provider.is_loaded() is False

    def test_provider_defaults(self):
        """Test provider default values."""
        from backend.app.llm.provider import HuggingFaceLLMProvider

        provider = HuggingFaceLLMProvider()

        assert provider.model_name == "Qwen/Qwen3-1.7B"
        assert provider.max_new_tokens == 2048
        assert provider.temperature == 0.7
        assert provider.top_p == 0.9

    def test_model_info_before_load(self):
        """Test model info can be retrieved before loading."""
        from backend.app.llm.provider import HuggingFaceLLMProvider

        provider = HuggingFaceLLMProvider(
            model_name="test-model",
            device="cpu",
        )

        info = provider.get_model_info()

        assert info["provider"] == "huggingface"
        assert info["model"] == "test-model"
        assert info["loaded"] is False

    def test_custom_generation_settings(self):
        """Test custom generation settings."""
        from backend.app.llm.provider import HuggingFaceLLMProvider

        provider = HuggingFaceLLMProvider(
            model_name="test-model",
            device="cpu",
            max_new_tokens=1024,
            temperature=0.5,
            top_p=0.95,
        )

        assert provider.max_new_tokens == 1024
        assert provider.temperature == 0.5
        assert provider.top_p == 0.95


class TestDeviceDetection:
    """Tests for device detection."""

    def test_detect_device_returns_string(self):
        """Test device detection returns a valid string."""
        from backend.app.llm.provider import detect_device

        device = detect_device()

        assert device in ["cuda", "mps", "cpu"]

    def test_device_detection_without_torch(self):
        """Test device detection handles missing torch."""
        from backend.app.llm.provider import detect_device

        # Should not raise, just return cpu
        device = detect_device()
        assert isinstance(device, str)


class TestLLMProviderFactory:
    """Tests for LLM provider factory."""

    def test_create_mock_provider(self):
        """Test creating mock provider."""
        from backend.app.llm.provider import create_llm_provider

        provider = create_llm_provider(provider_type="mock")

        assert provider.get_model_info()["provider"] == "mock"

    def test_create_huggingface_provider(self):
        """Test creating HuggingFace provider (without loading)."""
        from backend.app.llm.provider import create_llm_provider

        provider = create_llm_provider(
            provider_type="huggingface",
            model_name="test-model",
            device="cpu",
        )

        assert provider.get_model_info()["provider"] == "huggingface"

    def test_factory_uses_env_defaults(self):
        """Test factory uses environment defaults."""
        from backend.app.llm.provider import create_llm_provider

        # Should not raise
        provider = create_llm_provider()
        assert provider is not None


class TestNoopReranker:
    """Tests for noop reranker."""

    def test_rerank_returns_chunks(self):
        """Test noop reranker returns chunks as-is."""
        from rag.reranking.reranker import NoopReranker
        import asyncio

        reranker = NoopReranker()
        chunks = [{"id": "1"}, {"id": "2"}, {"id": "3"}]

        result = asyncio.run(reranker.rerank("query", chunks, top_n=2))

        assert len(result) == 2
        assert result[0]["id"] == "1"


class TestDatabaseSchema:
    """Tests for database schema (requires pgvector)."""

    def test_document_model(self):
        """Test document model creation."""
        pytest.importorskip("pgvector")
        from backend.app.core.database import Document

        doc = Document(
            id="test-id",
            title="Test Document",
            document_type="sop",
        )

        assert doc.id == "test-id"
        assert doc.title == "Test Document"
        assert doc.classification == "public"

    def test_chunk_model(self):
        """Test chunk model creation."""
        pytest.importorskip("pgvector")
        from backend.app.core.database import Chunk

        chunk = Chunk(
            id="chunk-id",
            document_id="doc-id",
            chunk_index=0,
            content="Test content",
        )

        assert chunk.id == "chunk-id"
        assert chunk.document_id == "doc-id"
        assert chunk.chunk_index == 0


class TestIngestionPipeline:
    """Tests for ingestion pipeline (requires asyncpg)."""

    def test_pipeline_initialization(self):
        """Test pipeline can be initialized."""
        pytest.importorskip("asyncpg")
        from rag.ingestion.pipeline import DocumentIngestionPipeline

        pipeline = DocumentIngestionPipeline()

        assert pipeline.embedding_service is not None
        assert pipeline.chunker is not None
        assert pipeline.cleaner is not None

    def test_get_loader(self):
        """Test loader selection."""
        pytest.importorskip("asyncpg")
        from rag.ingestion.pipeline import DocumentIngestionPipeline

        pipeline = DocumentIngestionPipeline()

        # Test different file types
        assert pipeline._get_loader("test.pdf") is not None
        assert pipeline._get_loader("test.docx") is not None
        assert pipeline._get_loader("test.txt") is not None
        assert pipeline._get_loader("test.md") is not None
        assert pipeline._get_loader("test.xyz") is None


class TestQwenLocalProvider:
    """Tests for QwenLocalProvider (configuration only, no model download)."""

    def test_provider_initialization(self):
        """Test provider can be initialized without downloading model."""
        from backend.app.llm.provider import QwenLocalProvider

        provider = QwenLocalProvider(
            model_name="test-model",
            device="cpu",
            use_4bit=False,
        )

        assert provider.model_name == "test-model"
        assert provider.device == "cpu"
        assert provider.use_4bit is False
        assert provider.is_loaded() is False

    def test_provider_defaults(self):
        """Test provider default values."""
        from backend.app.llm.provider import QwenLocalProvider

        provider = QwenLocalProvider(model_name="test-model", device="cpu")

        assert provider.max_new_tokens == 2048
        assert provider.temperature == 0.7
        assert provider.top_p == 0.9

    def test_model_info_before_load(self):
        """Test model info can be retrieved before loading."""
        from backend.app.llm.provider import QwenLocalProvider

        provider = QwenLocalProvider(
            model_name="test-model",
            device="cpu",
        )

        info = provider.get_model_info()

        assert info["provider"] == "qwen_local"
        assert info["model"] == "test-model"
        assert info["loaded"] is False

    def test_strip_thinking_tags(self):
        """Test thinking tag removal."""
        from backend.app.llm.provider import QwenLocalProvider

        text_with_tags = "<think>Some reasoning here</think>\n\nFinal answer here."
        result = QwenLocalProvider._strip_thinking_tags(text_with_tags)
        assert result == "Final answer here."
        assert "<think>" not in result

    def test_strip_thinking_tags_unclosed(self):
        """Test removal of unclosed thinking tags."""
        from backend.app.llm.provider import QwenLocalProvider

        text = "<think>Some reasoning without closing tag"
        result = QwenLocalProvider._strip_thinking_tags(text)
        assert "<think>" not in result

    def test_strip_thinking_tags_no_tags(self):
        """Test text without thinking tags passes through."""
        from backend.app.llm.provider import QwenLocalProvider

        text = "Normal response without tags."
        result = QwenLocalProvider._strip_thinking_tags(text)
        assert result == text

    def test_create_factory_qwen_local(self):
        """Test factory creates QwenLocalProvider."""
        from backend.app.llm.provider import create_llm_provider

        provider = create_llm_provider(
            provider_type="qwen_local",
            model_name="test-model",
            device="cpu",
            use_4bit=False,
        )

        assert provider.get_model_info()["provider"] == "qwen_local"

    def test_factory_qwen_local_uses_env(self):
        """Test factory reads env for qwen_local."""
        import os
        from backend.app.llm.provider import create_llm_provider

        os.environ["LLM_PROVIDER"] = "qwen_local"
        os.environ["LLM_MODEL"] = "test-model"
        os.environ["LOCAL_MODEL_4BIT"] = "false"

        try:
            provider = create_llm_provider()
            assert provider.get_model_info()["provider"] == "qwen_local"
        finally:
            del os.environ["LLM_PROVIDER"]
            del os.environ["LLM_MODEL"]
            del os.environ["LOCAL_MODEL_4BIT"]


class TestIntegrationLLM:
    """Integration tests for real LLM (requires model download)."""

    def test_real_provider_loads(self):
        """Test real provider can load model."""
        if os.getenv("RUN_LLM_INTEGRATION_TESTS") != "true":
            pytest.skip("Integration test disabled. Set RUN_LLM_INTEGRATION_TESTS=true to enable.")

        from backend.app.llm.provider import HuggingFaceLLMProvider
        import asyncio

        provider = HuggingFaceLLMProvider(
            model_name="Qwen/Qwen3-1.7B",
            device="auto",
        )

        # This will download the model on first run
        response = asyncio.run(provider.generate("What is an FIR?", max_tokens=100))

        assert len(response) > 0
        assert provider.is_loaded() is True

    def test_qwen_local_provider_loads(self):
        """Test QwenLocalProvider loads and generates clean output."""
        if os.getenv("RUN_LLM_INTEGRATION_TESTS") != "true":
            pytest.skip("Integration test disabled. Set RUN_LLM_INTEGRATION_TESTS=true to enable.")

        from backend.app.llm.provider import QwenLocalProvider
        import asyncio

        provider = QwenLocalProvider(
            model_name="Qwen/Qwen3-1.7B",
            device="auto",
            use_4bit=True,
        )

        response = asyncio.run(provider.generate(
            "Explain what an FIR is in 1 sentence.",
            max_tokens=128,
        ))

        assert len(response) > 0
        assert "<think>" not in response
        assert "</think>" not in response
        assert provider.is_loaded() is True
