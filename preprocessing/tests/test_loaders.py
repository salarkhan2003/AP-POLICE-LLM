"""Tests for document loaders."""

from preprocessing.loaders.text_loader import TextLoader


class TestTextLoader:
    """Tests for TextLoader."""

    def test_supported_formats(self):
        """Test supported formats."""
        loader = TextLoader()
        formats = loader.supported_formats()
        assert "txt" in formats
        assert "md" in formats

    def test_validate_file(self):
        """Test file validation."""
        import tempfile
        import os

        loader = TextLoader()
        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as f:
            f.write(b"test content")
            path = f.name

        try:
            assert loader.validate_file(path)
        finally:
            os.unlink(path)
