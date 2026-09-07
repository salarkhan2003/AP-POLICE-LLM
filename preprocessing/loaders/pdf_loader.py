"""PDF document loader."""

import os
from typing import Any
from preprocessing.loaders.base import DocumentLoader


class PDFLoader(DocumentLoader):
    """Loader for PDF documents using PyMuPDF (fitz)."""

    def load(self, file_path: str) -> dict[str, Any]:
        """Load a PDF document.

        Args:
            file_path: Path to PDF file.

        Returns:
            Dictionary with content, metadata, and pages.
        """
        if not self.validate_file(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        try:
            import fitz  # PyMuPDF
        except ImportError:
            raise ImportError(
                "PyMuPDF not installed. Install with: pip install pymupdf"
            )

        doc = fitz.open(file_path)
        pages = []
        full_text = []

        for page_num, page in enumerate(doc):
            text = page.get_text()
            if text.strip():
                pages.append({
                    "page_number": page_num + 1,
                    "content": text,
                })
                full_text.append(text)

        metadata = {
            "source_file": os.path.basename(file_path),
            "file_path": file_path,
            "format": "pdf",
            "page_count": len(doc),
            "title": doc.metadata.get("title", os.path.basename(file_path)),
            "author": doc.metadata.get("author", ""),
            "subject": doc.metadata.get("subject", ""),
        }

        doc.close()

        return {
            "content": "\n\n".join(full_text),
            "metadata": metadata,
            "format": "pdf",
            "pages": pages,
        }

    def supported_formats(self) -> list[str]:
        """Return supported formats."""
        return ["pdf"]
