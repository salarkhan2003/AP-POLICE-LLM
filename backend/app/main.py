"""FastAPI application for AP Police LLM."""

import os
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api import health, copilot, knowledge, fir, reports, admin
from backend.app.core.config import settings

logger = logging.getLogger(__name__)


def _log_startup_diagnostics():
    """Log GPU, model, and environment info at startup."""
    try:
        import torch
        cuda_ok = torch.cuda.is_available()
        gpu_name = torch.cuda.get_device_name(0) if cuda_ok else "N/A"
        vram = f"{torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB" if cuda_ok else "N/A"
        logger.info(f"CUDA available: {cuda_ok}  |  GPU: {gpu_name}  |  VRAM: {vram}")
    except Exception as e:
        logger.warning(f"Could not detect GPU: {e}")

    logger.info(
        f"LLM provider={settings.LLM_PROVIDER}  model={settings.LLM_MODEL}  "
        f"device={settings.LLM_DEVICE}  4bit={settings.LOCAL_MODEL_4BIT}"
    )
    logger.info(f"HF_HOME={settings.hf_home}")
    logger.info(f"DATABASE_URL host={settings.POSTGRES_HOST}:{settings.POSTGRES_PORT}")
    logger.info(f"CORS origins={settings.CORS_ORIGINS}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle: startup and shutdown."""
    logger.info("Starting AP Police LLM API (env=%s)", settings.APP_ENV)
    settings.warn_defaults()
    _log_startup_diagnostics()
    yield
    logger.info("Shutting down AP Police LLM API")


app = FastAPI(
    title="AP Police LLM API",
    description="Secure AI Copilot for Andhra Pradesh Police",
    version="0.1.0",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, tags=["System"])
app.include_router(copilot.router, prefix="/api/copilot", tags=["Copilot"])
app.include_router(knowledge.router, prefix="/api/v1/knowledge", tags=["Knowledge"])
app.include_router(fir.router, prefix="/api/v1/fir", tags=["FIR Assistant"])
app.include_router(reports.router, prefix="/api/v1/reports", tags=["Reports"])
app.include_router(admin.router, prefix="/api/v1/admin", tags=["Admin"])


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "service": "AP Police LLM API",
        "version": "0.1.0",
        "status": "running",
    }
