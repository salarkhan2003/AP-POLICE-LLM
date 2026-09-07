"""Tests for API endpoints."""

import pytest
from httpx import AsyncClient, ASGITransport

from app.main import app


@pytest.mark.asyncio
async def test_chat_placeholder():
    """Test chat endpoint placeholder."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/api/v1/copilot/chat",
            json={"message": "Hello"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "response" in data
        assert "conversation_id" in data


@pytest.mark.asyncio
async def test_search_placeholder():
    """Test search endpoint placeholder."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/api/v1/knowledge/search",
            json={"query": "FIR procedure"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "results" in data


@pytest.mark.asyncio
async def test_fir_draft_placeholder():
    """Test FIR draft endpoint placeholder."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(
            "/api/v1/fir/draft",
            json={"complaint_text": "Test complaint"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "draft_text" in data
