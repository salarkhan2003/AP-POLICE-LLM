"""Health check endpoints."""

import logging
from datetime import datetime

from fastapi import APIRouter

from backend.app.core.config import settings

logger = logging.getLogger(__name__)
router = APIRouter()

_model_loaded = False
_model_provider = None
_model_name = None


def set_model_status(loaded: bool, provider: str = None, model_name: str = None):
    """Called by copilot module after first successful generation."""
    global _model_loaded, _model_provider, _model_name
    _model_loaded = loaded
    if provider:
        _model_provider = provider
    if model_name:
        _model_name = model_name


@router.get("/health")
async def health_check():
    """Health check — returns service status and provider info."""
    groq_ok = bool(settings.GROQ_API_KEY)

    status = "healthy" if groq_ok else "degraded"
    result = {
        "status": status,
        "timestamp": datetime.utcnow().isoformat(),
        "service": "ap-police-llm-api",
        "version": "0.1.0",
        "environment": settings.APP_ENV,
        "checks": {
            "groq_api_key": "configured" if groq_ok else "missing",
            "model": "loaded" if _model_loaded else "not_loaded",
            "model_name": _model_name or settings.GROQ_MODEL,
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
        "model_name": settings.GROQ_MODEL,
        "timestamp": datetime.utcnow().isoformat(),
    }
