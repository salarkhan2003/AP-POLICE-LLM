"""Base interface for metadata extraction."""

from abc import ABC, abstractmethod


class MetadataExtractor(ABC):
    """Abstract base class for metadata extraction.

    Extracts structured metadata from documents for use
    in RAG filtering and organization.
    """

    @abstractmethod
    def extract(self, content: dict, file_path: str) -> dict:
        """Extract metadata from document content.

        Args:
            content: Document content dictionary.
            file_path: Original file path.

        Returns:
            Dictionary of extracted metadata including:
                - document_type
                - language
                - classification
                - dates
                - jurisdiction
                - etc.
        """
        ...
