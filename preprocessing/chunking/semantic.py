"""Semantic chunking implementation."""

from preprocessing.chunking.base import DocumentChunk, DocumentChunker


class SemanticChunker(DocumentChunker):
    """Semantic text chunking.

    Splits text at semantic boundaries (paragraphs, sections)
    while respecting maximum chunk size.

    TODO: Implement sentence-level semantic chunking using:
    - Sentence transformers for similarity
    - Section/heading detection
    - Paragraph boundary detection
    - Telugu sentence boundary detection
    """

    def chunk(
        self,
        text: str,
        chunk_size: int = 512,
        chunk_overlap: int = 64,
    ) -> list[DocumentChunk]:
        """Split text at semantic boundaries.

        TODO: Implement proper semantic chunking.
        Currently falls back to paragraph-based splitting.
        """
        if not text:
            return []

        # Split by double newlines (paragraphs)
        paragraphs = text.split("\n\n")

        chunks = []
        current_chunk = ""
        chunk_index = 0
        start_offset = 0

        for para in paragraphs:
            para = para.strip()
            if not para:
                continue

            # If adding this paragraph exceeds chunk size, save current chunk
            if current_chunk and len(current_chunk) + len(para) + 2 > chunk_size:
                chunks.append(
                    DocumentChunk(
                        text=current_chunk.strip(),
                        chunk_index=chunk_index,
                        start_offset=start_offset,
                        end_offset=start_offset + len(current_chunk),
                        metadata={"chunking_method": "semantic"},
                    )
                )
                chunk_index += 1
                start_offset = start_offset + len(current_chunk)
                current_chunk = para
            else:
                current_chunk = current_chunk + "\n\n" + para if current_chunk else para

        # Add final chunk
        if current_chunk.strip():
            chunks.append(
                DocumentChunk(
                    text=current_chunk.strip(),
                    chunk_index=chunk_index,
                    start_offset=start_offset,
                    end_offset=start_offset + len(current_chunk),
                    metadata={"chunking_method": "semantic"},
                )
            )

        return chunks
