"""Base interface for document chunking."""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class DocumentChunk:
    """Represents a chunk of a document."""

    text: str
    chunk_index: int
    start_offset: int
    end_offset: int
    metadata: dict | None = None


class DocumentChunker(ABC):
    """Abstract base class for document chunking.

    Chunking strategies split documents into manageable pieces
    for embedding and retrieval.
    """

    @abstractmethod
    def chunk(
        self,
        text: str,
        chunk_size: int = 512,
        chunk_overlap: int = 64,
    ) -> list[DocumentChunk]:
        """Split text into chunks.

        Args:
            text: Text to chunk.
            chunk_size: Maximum tokens per chunk.
            chunk_overlap: Overlap between chunks.

        Returns:
            List of DocumentChunk objects.
        """
        ...
