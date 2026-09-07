"""Base interface for document loaders."""

from abc import ABC, abstractmethod
from typing import Any


class DocumentLoader(ABC):
    """Abstract base class for document loaders.

    All document loaders must implement this interface
    to ensure consistent document loading across formats.
    """

    @abstractmethod
    def load(self, file_path: str) -> dict[str, Any]:
        """Load a document from file path.

        Args:
            file_path: Path to the document file.

        Returns:
            Dictionary containing:
                - content: Extracted text content
                - metadata: Document metadata
                - format: Source file format

        Raises:
            FileNotFoundError: If file does not exist.
            ValueError: If file format is not supported.
        """
        ...

    @abstractmethod
    def supported_formats(self) -> list[str]:
        """Return list of supported file extensions.

        Returns:
            List of file extensions (e.g., ["pdf", "docx"]).
        """
        ...

    def validate_file(self, file_path: str) -> bool:
        """Validate that a file can be loaded.

        Args:
            file_path: Path to validate.

        Returns:
            True if file is valid, False otherwise.
        """
        import os

        if not os.path.exists(file_path):
            return False

        ext = file_path.rsplit(".", 1)[-1].lower()
        return ext in self.supported_formats()
