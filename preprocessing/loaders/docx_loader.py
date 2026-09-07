"""Word document loader."""

import os
from typing import Any
from preprocessing.loaders.base import DocumentLoader


class DOCXLoader(DocumentLoader):
    """Loader for DOCX documents using python-docx."""

    def load(self, file_path: str) -> dict[str, Any]:
        """Load a DOCX document.

        Args:
            file_path: Path to DOCX file.

        Returns:
            Dictionary with content, metadata, and paragraphs.
        """
        if not self.validate_file(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        try:
            from docx import Document as DocxDocument
        except ImportError:
            raise ImportError(
                "python-docx not installed. Install with: pip install python-docx"
            )

        doc = DocxDocument(file_path)
        
        # Extract text from paragraphs
        paragraphs = []
        full_text = []
        
        for i, para in enumerate(doc.paragraphs):
            text = para.text.strip()
            if text:
                paragraphs.append({
                    "paragraph_index": i,
                    "content": text,
                    "style": para.style.name if para.style else "Normal",
                })
                full_text.append(text)

        # Extract text from tables
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    full_text.append(row_text)

        # Get document properties
        core_props = doc.core_properties
        metadata = {
            "source_file": os.path.basename(file_path),
            "file_path": file_path,
            "format": "docx",
            "title": core_props.title or os.path.basename(file_path),
            "author": core_props.author or "",
            "subject": core_props.subject or "",
            "paragraph_count": len(paragraphs),
        }

        return {
            "content": "\n\n".join(full_text),
            "metadata": metadata,
            "format": "docx",
            "paragraphs": paragraphs,
        }

    def supported_formats(self) -> list[str]:
        """Return supported formats."""
        return ["docx"]
