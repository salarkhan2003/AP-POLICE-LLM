"""Tests for text cleaners."""

from preprocessing.cleaning.text_cleaner import DefaultTextCleaner


class TestDefaultTextCleaner:
    """Tests for DefaultTextCleaner."""

    def test_clean_empty_text(self):
        """Test cleaning empty text."""
        cleaner = DefaultTextCleaner()
        assert cleaner.clean("") == ""

    def test_clean_whitespace(self):
        """Test whitespace normalization."""
        cleaner = DefaultTextCleaner()
        text = "Hello   world  "
        result = cleaner.clean(text)
        assert "  " not in result

    def test_clean_control_chars(self):
        """Test control character removal."""
        cleaner = DefaultTextCleaner()
        text = "Hello\x00world"
        result = cleaner.clean(text)
        assert "\x00" not in result

    def test_preserve_newlines(self):
        """Test that newlines are preserved."""
        cleaner = DefaultTextCleaner()
        text = "Line 1\nLine 2"
        result = cleaner.clean(text)
        assert "\n" in result
