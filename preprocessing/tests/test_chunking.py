"""Tests for document chunking."""

from preprocessing.chunking.fixed_size import FixedSizeChunker


class TestFixedSizeChunker:
    """Tests for FixedSizeChunker."""

    def test_chunk_empty_text(self):
        """Test chunking empty text."""
        chunker = FixedSizeChunker()
        chunks = chunker.chunk("")
        assert len(chunks) == 0

    def test_chunk_short_text(self):
        """Test chunking text shorter than chunk size."""
        chunker = FixedSizeChunker()
        text = "Short text"
        chunks = chunker.chunk(text, chunk_size=100)
        assert len(chunks) == 1
        assert chunks[0].text == text

    def test_chunk_long_text(self):
        """Test chunking text longer than chunk size."""
        chunker = FixedSizeChunker()
        text = "Word " * 100  # 500 characters
        chunks = chunker.chunk(text, chunk_size=100)
        assert len(chunks) > 1

    def test_chunk_preserves_content(self):
        """Test that chunking preserves all content."""
        chunker = FixedSizeChunker()
        text = "First part. Second part. Third part."
        chunks = chunker.chunk(text, chunk_size=15)
        combined = " ".join(c.text for c in chunks)
        # All words should be present (may be duplicated due to overlap)
        assert "First" in combined
        assert "Second" in combined
        assert "Third" in combined
