"""Text chunking for RAG."""

from dataclasses import dataclass


@dataclass
class RAGChunk:
    """Chunk for RAG storage."""

    text: str
    chunk_index: int
    document_id: str
    metadata: dict | None = None


class RAGTextChunker:
    """Text chunker optimized for RAG retrieval.

    TODO: Implement chunking strategies:
    - Fixed-size with overlap
    - Semantic chunking
    - Section-aware chunking
    - Sentence-level chunking
    """

    def __init__(
        self,
        chunk_size: int = 512,
        chunk_overlap: int = 64,
    ):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk(
        self,
        text: str,
        document_id: str,
        metadata: dict | None = None,
    ) -> list[RAGChunk]:
        """Split text into chunks for RAG.

        Args:
            text: Text to chunk.
            document_id: Document identifier.
            metadata: Optional metadata to attach.

        Returns:
            List of RAGChunk objects.

        TODO: Implement chunking
        """
        if not text:
            return []

        # Basic fixed-size chunking
        chunks = []
        start = 0
        chunk_index = 0

        while start < len(text):
            end = min(start + self.chunk_size, len(text))

            # Try to break at word boundary
            if end < len(text):
                last_space = text.rfind(" ", start, end)
                if last_space > start:
                    end = last_space

            chunk_text = text[start:end].strip()
            if chunk_text:
                chunks.append(
                    RAGChunk(
                        text=chunk_text,
                        chunk_index=chunk_index,
                        document_id=document_id,
                        metadata=metadata,
                    )
                )
                chunk_index += 1

            start = end - self.chunk_overlap if end < len(text) else len(text)

        return chunks
