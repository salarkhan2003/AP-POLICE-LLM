"""Plain text document loader."""

import os
from typing import Any
from preprocessing.loaders.base import DocumentLoader


class TextLoader(DocumentLoader):
    """Loader for plain text documents (TXT, MD)."""

    def load(self, file_path: str) -> dict[str, Any]:
        """Load a text document.

        Args:
            file_path: Path to text file.

        Returns:
            Dictionary with content and metadata.
        """
        if not self.validate_file(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        # Try UTF-8 first, fall back to latin-1
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
        except UnicodeDecodeError:
            with open(file_path, "r", encoding="latin-1") as f:
                content = f.read()

        metadata = {
            "source_file": os.path.basename(file_path),
            "file_path": file_path,
            "format": "text",
            "char_count": len(content),
            "line_count": content.count("\n") + 1,
            "title": os.path.splitext(os.path.basename(file_path))[0],
        }

        return {
            "content": content,
            "metadata": metadata,
            "format": "text",
        }

    def supported_formats(self) -> list[str]:
        """Return supported formats."""
        return ["txt", "md", "text"]
