"""Document parsing for RAG."""

from dataclasses import dataclass
from typing import Any


@dataclass
class ParsedDocument:
    """Parsed document content."""

    content: str
    metadata: dict[str, Any]
    format: str
    page_count: int | None = None


class DocumentParser:
    """Parser for different document formats.

    TODO: Implement parsers for:
    - PDF (using PyMuPDF or pdfplumber)
    - DOCX (using python-docx)
    - TXT/MD (plain text)
    - HTML (using BeautifulSoup)
    - Images (using OCR)
    """

    def parse(self, file_path: str) -> ParsedDocument:
        """Parse a document file.

        Args:
            file_path: Path to document.

        Returns:
            ParsedDocument with content and metadata.

        TODO: Implement parsing logic
        """
        raise NotImplementedError(
            "Document parsing not yet implemented. "
            "Use preprocessing module loaders."
        )

    def supported_formats(self) -> list[str]:
        """Get list of supported formats.

        Returns:
            List of supported file extensions.
        """
        return ["pdf", "docx", "txt", "md"]
