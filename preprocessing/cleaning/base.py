"""Base interface for text cleaners."""

from abc import ABC, abstractmethod


class TextCleaner(ABC):
    """Abstract base class for text cleaners.

    Text cleaners normalize and clean extracted text
    for downstream processing.
    """

    @abstractmethod
    def clean(self, text: str) -> str:
        """Clean and normalize text.

        Args:
            text: Raw text to clean.

        Returns:
            Cleaned and normalized text.
        """
        ...
