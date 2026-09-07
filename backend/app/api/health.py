"""Health check endpoints."""

import logging
from datetime import datetime

import asyncpg
from fastapi import APIRouter

from backend.app.core.config import settings

logger = logging.getLogger(__name__)
router = APIRouter()

_model_loaded = False
_model_provider = None


def set_model_status(loaded: bool, provider: str = None):
    """Called by copilot module after first successful generation."""
    global _model_loaded, _model_provider
    _model_loaded = loaded
    _model_provider = provider


async def _check_db() -> bool:
    """Check database connectivity."""
    try:
        conn_str = settings.database_url.replace("+asyncpg", "")
        conn = await asyncpg.connect(conn_str, timeout=3)
        await conn.close()
        return True
    except Exception:
        return False


@router.get("/health")
async def health_check():
    """Health check endpoint.

    Returns:
        Service health status including database connectivity.
    """
    db_ok = await _check_db()

    status = "healthy" if db_ok else "degraded"
    result = {
        "status": status,
        "timestamp": datetime.utcnow().isoformat(),
        "service": "ap-police-llm-api",
        "version": "0.1.0",
        "environment": settings.APP_ENV,
        "checks": {
            "database": "ok" if db_ok else "unavailable",
            "model": "loaded" if _model_loaded else "not_loaded",
            "model_provider": _model_provider or settings.LLM_PROVIDER,
        },
    }
    return result


@router.get("/version")
async def version():
    """Version information endpoint."""
    return {
        "version": "0.1.0",
        "build": settings.APP_ENV,
        "model_provider": settings.LLM_PROVIDER,
        "model_name": settings.LLM_MODEL,
        "timestamp": datetime.utcnow().isoformat(),
    }
