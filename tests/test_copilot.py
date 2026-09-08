"""Tests for copilot API endpoints.

Covers source_category routing, evidence response, abstention behavior,
citation metadata, and response schema.
"""

import pytest
import sys
from pathlib import Path
from unittest.mock import AsyncMock, patch, MagicMock

sys.path.insert(0, str(Path(__file__).parent.parent))


# ---------------------------------------------------------------------------
# Source category routing
# ---------------------------------------------------------------------------

class TestSourceCategoryRouting:
    """Tests for source_category routing to correct FAISS index."""

    def test_public_route_returns_public_retrieval(self):
        """source_category='public' routes to the public retrieval service."""
        from backend.app.api.copilot import _get_retrieval_service, _public_retrieval
        svc = _get_retrieval_service("public")
        assert svc is _public_retrieval

    def test_crime_route_returns_crime_retrieval(self):
        """source_category='crime_case_demo' routes to the crime retrieval service."""
        from backend.app.api.copilot import _get_retrieval_service, _crime_retrieval
        svc = _get_retrieval_service("crime_case_demo")
        assert svc is _crime_retrieval

    def test_unknown_defaults_to_public(self):
        """Unknown source_category falls back to public."""
        from backend.app.api.copilot import _get_retrieval_service, _public_retrieval
        svc = _get_retrieval_service("unknown_category")
        assert svc is _public_retrieval


# ---------------------------------------------------------------------------
# Evidence response schema
# ---------------------------------------------------------------------------

class TestEvidenceResponse:
    """Tests for the evidence info in ChatResponse."""

    def test_chat_response_has_evidence_field(self):
        """ChatResponse includes evidence field with required keys."""
        from backend.app.api.copilot import ChatResponse, EvidenceInfo
        evidence = EvidenceInfo(
            total_chunks_retrieved=3,
            top_score=0.85,
            avg_score=0.72,
            source_index="crime_case_demo",
            abstained=False,
        )
        resp = ChatResponse(
            answer="test",
            sources=[],
            evidence=evidence,
            confidence=0.72,
            retrieved_chunks=[],
            query_id="test-id",
            model_info={"model": "test"},
            source_category="crime_case_demo",
        )
        assert resp.evidence.total_chunks_retrieved == 3
        assert resp.evidence.top_score == 0.85
        assert resp.evidence.abstained is False

    def test_source_document_has_chunk_preview(self):
        """SourceDocument includes optional chunk_preview."""
        from backend.app.api.copilot import SourceDocument
        src = SourceDocument(
            title="Test",
            document_type="SOP",
            relevance_score=0.9,
            source_category="public",
            chunk_preview="First 200 chars of content...",
        )
        assert src.chunk_preview == "First 200 chars of content..."

    def test_source_document_category_optional(self):
        """SourceDocument source_category is optional."""
        from backend.app.api.copilot import SourceDocument
        src = SourceDocument(
            title="Test",
            document_type="SOP",
            relevance_score=0.9,
        )
        assert src.source_category is None


# ---------------------------------------------------------------------------
# Abstention behavior
# ---------------------------------------------------------------------------

class TestAbstentionBehavior:
    """Tests for insufficient-evidence abstention."""

    def test_abstention_threshold_defined(self):
        """ABSTENTION_THRESHOLD constant is defined and reasonable."""
        from backend.app.api.copilot import ABSTENTION_THRESHOLD
        assert 0.0 < ABSTENTION_THRESHOLD < 1.0

    def test_abstention_message_defined(self):
        """ABSTENTION_MESSAGE is a non-empty string."""
        from backend.app.api.copilot import ABSTENTION_MESSAGE
        assert isinstance(ABSTENTION_MESSAGE, str)
        assert len(ABSTENTION_MESSAGE) > 20

    def test_evidence_abstained_flag(self):
        """EvidenceInfo supports abstained=True."""
        from backend.app.api.copilot import EvidenceInfo
        ev = EvidenceInfo(
            total_chunks_retrieved=0,
            top_score=0.0,
            avg_score=0.0,
            source_index="public",
            abstained=True,
        )
        assert ev.abstained is True

    def test_chat_response_abstained_field(self):
        """ChatResponse supports abstained via evidence."""
        from backend.app.api.copilot import ChatResponse, EvidenceInfo
        evidence = EvidenceInfo(
            total_chunks_retrieved=0,
            top_score=0.0,
            avg_score=0.0,
            source_index="public",
            abstained=True,
        )
        resp = ChatResponse(
            answer="I could not find sufficient information...",
            sources=[],
            evidence=evidence,
            confidence=0.0,
            retrieved_chunks=[],
            query_id="test",
            model_info={},
            source_category="public",
        )
        assert resp.evidence.abstained is True
        assert len(resp.sources) == 0


# ---------------------------------------------------------------------------
# Citation metadata
# ---------------------------------------------------------------------------

class TestCitationMetadata:
    """Tests for citation data flowing through the pipeline."""

    def test_citation_tracker_captures_metadata(self):
        """CitationTracker preserves page_number and metadata from chunks."""
        from rag.citations.citation_tracker import CitationTracker
        tracker = CitationTracker()
        chunk = {
            "id": "c1",
            "document_id": "d1",
            "title": "SOP FIR",
            "document_type": "SOP",
            "content": "FIR registration content",
            "page_number": 5,
            "metadata": {"source_category": "crime_case_demo"},
        }
        tracker.add_citation(chunk, 0.92)
        citations = tracker.get_citations()
        assert len(citations) == 1
        assert citations[0].page_number == 5
        assert citations[0].title == "SOP FIR"

    def test_citation_to_dict_includes_fields(self):
        """Citation.to_dict() returns expected keys."""
        from rag.citations.citation_tracker import CitationTracker
        tracker = CitationTracker()
        chunk = {
            "id": "c1",
            "document_id": "d1",
            "title": "BNS Guide",
            "document_type": "manual",
            "content": "BNS content",
            "page_number": 12,
        }
        tracker.add_citation(chunk, 0.88)
        d = tracker.to_dict()[0]
        assert "title" in d
        assert "page_number" in d
        assert "relevance_score" in d
        assert d["page_number"] == 12


# ---------------------------------------------------------------------------
# Response schema completeness
# ---------------------------------------------------------------------------

class TestResponseSchema:
    """Tests for ChatRequest and ChatResponse schema completeness."""

    def test_chat_request_defaults(self):
        """ChatRequest has correct defaults."""
        from backend.app.api.copilot import ChatRequest
        req = ChatRequest(query="test")
        assert req.top_k == 5
        assert req.language == "en"
        assert req.source_category == "public"

    def test_chat_request_crime_category(self):
        """ChatRequest accepts crime_case_demo category."""
        from backend.app.api.copilot import ChatRequest
        req = ChatRequest(query="test", source_category="crime_case_demo")
        assert req.source_category == "crime_case_demo"

    def test_chat_response_all_fields(self):
        """ChatResponse contains all required fields."""
        from backend.app.api.copilot import ChatResponse, EvidenceInfo
        evidence = EvidenceInfo(
            total_chunks_retrieved=1,
            top_score=0.8,
            avg_score=0.8,
            source_index="public",
            abstained=False,
        )
        resp = ChatResponse(
            answer="test",
            sources=[],
            evidence=evidence,
            confidence=0.8,
            retrieved_chunks=[],
            query_id="q1",
            model_info={"model": "test"},
            source_category="public",
        )
        # Verify all expected fields exist
        assert hasattr(resp, "answer")
        assert hasattr(resp, "sources")
        assert hasattr(resp, "evidence")
        assert hasattr(resp, "confidence")
        assert hasattr(resp, "retrieved_chunks")
        assert hasattr(resp, "query_id")
        assert hasattr(resp, "model_info")
        assert hasattr(resp, "source_category")


# ---------------------------------------------------------------------------
# Endpoint tests (mocked)
# ---------------------------------------------------------------------------

class TestCopilotEndpoints:
    """Tests for copilot API endpoints."""

    def test_indices_endpoint_returns_both_categories(self):
        """GET /indices returns public and crime_case_demo."""
        from backend.app.api.copilot import list_indices
        import asyncio
        result = asyncio.run(list_indices())
        assert "public" in result
        assert "crime_case_demo" in result
        assert "chunks" in result["public"]
        assert "chunks" in result["crime_case_demo"]

    def test_conversations_endpoint(self):
        """GET /conversations returns empty list."""
        from backend.app.api.copilot import list_conversations
        import asyncio
        result = asyncio.run(list_conversations())
        assert result["conversations"] == []
        assert result["total"] == 0
