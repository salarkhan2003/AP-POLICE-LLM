"""Fixed-size chunking implementation."""

from preprocessing.chunking.base import DocumentChunk, DocumentChunker


class FixedSizeChunker(DocumentChunker):
    """Fixed-size text chunking.

    Splits text into chunks of approximately fixed size,
    respecting word boundaries when possible.
    """

    def chunk(
        self,
        text: str,
        chunk_size: int = 512,
        chunk_overlap: int = 64,
    ) -> list[DocumentChunk]:
        """Split text into fixed-size chunks.

        Args:
            text: Text to chunk.
            chunk_size: Maximum characters per chunk.
            chunk_overlap: Overlap between chunks.

        Returns:
            List of DocumentChunk objects.
        """
        if not text:
            return []

        chunks = []
        start = 0
        chunk_index = 0

        while start < len(text):
            end = min(start + chunk_size, len(text))

            # Try to break at word boundary
            if end < len(text):
                last_space = text.rfind(" ", start, end)
                if last_space > start:
                    end = last_space

            chunk_text = text[start:end].strip()
            if chunk_text:
                chunks.append(
                    DocumentChunk(
                        text=chunk_text,
                        chunk_index=chunk_index,
                        start_offset=start,
                        end_offset=end,
                        metadata={"chunking_method": "fixed_size"},
                    )
                )
                chunk_index += 1

            # Move to next chunk with overlap (ensure forward progress)
            if end < len(text):
                start = max(start + 1, end - chunk_overlap)
            else:
                start = len(text)

        return chunks
