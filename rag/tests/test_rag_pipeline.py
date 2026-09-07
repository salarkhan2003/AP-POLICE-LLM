"""Tests for RAG components."""

from rag.generation.prompt_builder import PromptBuilder
from rag.citations.citation_tracker import CitationTracker
from rag.chunking.text_chunker import RAGTextChunker


class TestPromptBuilder:
    """Tests for PromptBuilder."""

    def test_build_prompt(self):
        """Test prompt building."""
        builder = PromptBuilder()
        chunks = [
            {
                "content": "FIR filing procedure...",
                "metadata": {"title": "FIR SOP", "document_type": "SOP"},
            }
        ]
        prompt = builder.build("How to file FIR?", chunks)
        assert "FIR" in prompt
        assert "[1]" in prompt

    def test_build_with_language(self):
        """Test prompt building with language."""
        builder = PromptBuilder()
        prompt = builder.build_with_language("Query", [], "te")
        assert "Telugu" in prompt or "telugu" in prompt.lower()


class TestCitationTracker:
    """Tests for CitationTracker."""

    def test_add_citation(self):
        """Test adding citation."""
        tracker = CitationTracker()
        chunk = {
            "id": "chunk_1",
            "document_id": "doc_1",
            "metadata": {"title": "Test Doc", "document_type": "SOP"},
        }
        tracker.add_citation(chunk, 0.95)
        assert len(tracker.get_citations()) == 1

    def test_format_citations(self):
        """Test citation formatting."""
        tracker = CitationTracker()
        chunk = {
            "id": "chunk_1",
            "document_id": "doc_1",
            "metadata": {"title": "Test Doc", "document_type": "SOP"},
        }
        tracker.add_citation(chunk)
        formatted = tracker.format_citations()
        assert "Sources:" in formatted
        assert "Test Doc" in formatted


class TestRAGTextChunker:
    """Tests for RAGTextChunker."""

    def test_chunk_text(self):
        """Test text chunking."""
        chunker = RAGTextChunker(chunk_size=50, chunk_overlap=10)
        text = "Word " * 20  # 100 characters
        chunks = chunker.chunk(text, "doc_1")
        assert len(chunks) > 1

    def test_chunk_empty(self):
        """Test chunking empty text."""
        chunker = RAGTextChunker()
        chunks = chunker.chunk("", "doc_1")
        assert len(chunks) == 0
