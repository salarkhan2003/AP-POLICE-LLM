"""FastAPI application for AP Police LLM."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api import health, copilot
from backend.app.core.config import settings

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle: startup and shutdown."""
    logger.info("Starting AP Police LLM API (env=%s)", settings.APP_ENV)
    settings.warn_defaults()
    logger.info(
        f"LLM provider={settings.LLM_PROVIDER}  model={settings.GROQ_MODEL}"
    )
    logger.info(f"Demo index dir={settings.DEMO_INDEX_DIR}")
    logger.info(f"CORS origins={settings.CORS_ORIGINS}")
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


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "service": "AP Police LLM API",
        "version": "0.1.0",
        "status": "running",
    }
