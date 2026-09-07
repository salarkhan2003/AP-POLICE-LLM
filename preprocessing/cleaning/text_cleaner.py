"""Text cleaning implementation."""

import re
import unicodedata

from preprocessing.cleaning.base import TextCleaner


class DefaultTextCleaner(TextCleaner):
    """Default text cleaning implementation.

    Handles:
    - Unicode normalization
    - Whitespace normalization
    - Control character removal
    - Special character handling
    - Telugu text preservation
    """

    def __init__(
        self,
        normalize_unicode: bool = True,
        remove_control_chars: bool = True,
        normalize_whitespace: bool = True,
        preserve_telugu: bool = True,
    ):
        self.normalize_unicode = normalize_unicode
        self.remove_control_chars = remove_control_chars
        self.normalize_whitespace = normalize_whitespace
        self.preserve_telugu = preserve_telugu

    def clean(self, text: str) -> str:
        """Clean and normalize text.

        Args:
            text: Raw text to clean.

        Returns:
            Cleaned text.
        """
        if not text:
            return ""

        if self.normalize_unicode:
            text = self._normalize_unicode(text)

        if self.remove_control_chars:
            text = self._remove_control_chars(text)

        if self.normalize_whitespace:
            text = self._normalize_whitespace(text)

        return text.strip()

    def _normalize_unicode(self, text: str) -> str:
        """Normalize Unicode characters."""
        return unicodedata.normalize("NFC", text)

    def _remove_control_chars(self, text: str) -> str:
        """Remove control characters while preserving Telugu."""
        # Keep newlines and tabs
        return re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)

    def _normalize_whitespace(self, text: str) -> str:
        """Normalize whitespace sequences."""
        # Replace multiple spaces with single space
        text = re.sub(r"[^\S\n]+", " ", text)
        # Replace multiple newlines with double newline
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text
