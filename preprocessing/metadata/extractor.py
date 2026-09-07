"""Metadata extraction implementation."""

import os
from datetime import datetime

from preprocessing.metadata.base import MetadataExtractor


class DefaultMetadataExtractor(MetadataExtractor):
    """Default metadata extractor.

    Extracts basic metadata from file properties and content.
    TODO: Add more sophisticated extraction:
    - Document type detection from content
    - Language detection (Telugu/English)
    - Classification inference
    - Jurisdiction extraction
    - Date parsing from document content
    """

    def extract(self, content: dict, file_path: str) -> dict:
        """Extract metadata from document.

        Args:
            content: Document content dictionary.
            file_path: Original file path.

        Returns:
            Extracted metadata dictionary.
        """
        stat = os.stat(file_path)

        metadata = {
            "source_file": os.path.basename(file_path),
            "file_path": file_path,
            "file_size_bytes": stat.st_size,
            "format": content.get("format", "unknown"),
            "extraction_date": datetime.utcnow().isoformat(),
            "char_count": len(content.get("content", "")),
            "word_count": len(content.get("content", "").split()),
        }

        # Extract additional metadata if available
        if "metadata" in content:
            metadata.update(content["metadata"])

        return metadata
