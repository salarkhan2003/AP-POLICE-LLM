"""Citation tracking for RAG responses."""

from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class Citation:
    """A source citation."""

    chunk_id: str
    document_id: str
    title: str
    document_type: str
    relevance_score: float
    chunk_text: str
    page_number: Optional[int] = None
    metadata: dict[str, Any] = field(default_factory=dict)


class CitationTracker:
    """Track and manage source citations for responses.

    Ensures that all information in generated responses
    is properly attributed to source documents.
    """

    def __init__(self):
        """Initialize citation tracker."""
        self.citations: list[Citation] = []

    def add_citation(self, chunk: dict, score: float = 0.0) -> Citation:
        """Add a citation for a chunk.

        Args:
            chunk: Source chunk with metadata.
            score: Relevance score.

        Returns:
            Citation object.
        """
        citation = Citation(
            chunk_id=chunk.get("id", ""),
            document_id=chunk.get("document_id", ""),
            title=chunk.get("title", "Unknown Document"),
            document_type=chunk.get("document_type", "document"),
            relevance_score=score,
            chunk_text=chunk.get("content", ""),
            page_number=chunk.get("page_number"),
            metadata=chunk.get("metadata", {}),
        )
        self.citations.append(citation)
        return citation

    def get_citations(self) -> list[Citation]:
        """Get all citations.

        Returns:
            List of Citation objects.
        """
        return self.citations

    def format_citations(self) -> str:
        """Format citations for inclusion in response.

        Returns:
            Formatted citation string.
        """
        if not self.citations:
            return ""

        lines = ["Sources:"]
        for i, citation in enumerate(self.citations, 1):
            page_ref = f", page {citation.page_number}" if citation.page_number else ""
            lines.append(
                f"[{i}] {citation.title} ({citation.document_type}{page_ref})"
            )
        return "\n".join(lines)

    def to_dict(self) -> list[dict]:
        """Convert citations to dictionary list.

        Returns:
            List of citation dictionaries.
        """
        return [
            {
                "chunk_id": c.chunk_id,
                "document_id": c.document_id,
                "title": c.title,
                "document_type": c.document_type,
                "relevance_score": c.relevance_score,
                "page_number": c.page_number,
            }
            for c in self.citations
        ]

    def clear(self) -> None:
        """Clear all citations."""
        self.citations.clear()
