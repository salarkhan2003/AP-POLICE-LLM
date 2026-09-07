"""Tests for metadata extraction."""

from preprocessing.metadata.extractor import DefaultMetadataExtractor


class TestDefaultMetadataExtractor:
    """Tests for DefaultMetadataExtractor."""

    def test_extract_basic_metadata(self):
        """Test basic metadata extraction."""
        import tempfile
        import os

        extractor = DefaultMetadataExtractor()
        content = {"content": "Test content", "format": "text"}

        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("Test content")
            path = f.name

        try:
            metadata = extractor.extract(content, path)
            assert "source_file" in metadata
            assert "file_size_bytes" in metadata
            assert metadata["format"] == "text"
        finally:
            os.unlink(path)
