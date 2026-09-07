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
_model_name = None


def set_model_status(loaded: bool, provider: str = None, model_name: str = None):
    """Called by copilot module after first successful generation."""
    global _model_loaded, _model_provider, _model_name
    _model_loaded = loaded
    if provider:
        _model_provider = provider
    if model_name:
        _model_name = model_name


def _get_gpu_info() -> dict:
    """Detect CUDA availability and GPU name."""
    try:
        import torch
        if torch.cuda.is_available():
            return {
                "cuda_available": True,
                "gpu_name": torch.cuda.get_device_name(0),
                "vram_gb": round(torch.cuda.get_device_properties(0).total_memory / 1e9, 1),
                "cuda_version": torch.version.cuda or "unknown",
            }
    except Exception:
        pass
    return {"cuda_available": False, "gpu_name": None, "vram_gb": None, "cuda_version": None}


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
        Service health status including database connectivity and GPU info.
    """
    db_ok = await _check_db()
    gpu = _get_gpu_info()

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
            "model_name": _model_name or settings.LLM_MODEL,
            "model_provider": _model_provider or settings.LLM_PROVIDER,
            "quantization": "4bit" if settings.LOCAL_MODEL_4BIT else "none",
            "device": settings.LLM_DEVICE,
        },
        "gpu": gpu,
    }
    return result


@router.get("/version")
async def version():
    """Version information endpoint."""
    gpu = _get_gpu_info()
    return {
        "version": "0.1.0",
        "build": settings.APP_ENV,
        "model_provider": settings.LLM_PROVIDER,
        "model_name": settings.LLM_MODEL,
        "device": settings.LLM_DEVICE,
        "quantization": "4bit" if settings.LOCAL_MODEL_4BIT else "none",
        "gpu": gpu,
        "timestamp": datetime.utcnow().isoformat(),
    }
