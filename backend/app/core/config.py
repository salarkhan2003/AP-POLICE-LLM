"""Application configuration."""

import logging
from pydantic_settings import BaseSettings
from typing import List

logger = logging.getLogger(__name__)


class Settings(BaseSettings):
    """Application settings loaded from environment."""

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}

    # Application
    APP_NAME: str = "ap-police-llm"
    APP_ENV: str = "development"
    DEBUG: bool = True

    # Backend
    BACKEND_HOST: str = "0.0.0.0"
    BACKEND_PORT: int = 8000
    CORS_ORIGINS: List[str] = ["http://localhost:3000"]

    # LLM Configuration
    LLM_PROVIDER: str = "mock"  # groq | mock
    GROQ_MODEL: str = "qwen/qwen3.8-27b"
    GROQ_API_KEY: str = ""
    MAX_NEW_TOKENS: int = 2048
    TEMPERATURE: float = 0.7
    TOP_P: float = 0.9

    # Embeddings (for demo RAG)
    EMBEDDING_MODEL: str = "sentence-transformers/all-mpnet-base-v2"
    EMBEDDING_DIMENSION: int = 768

    # Demo RAG — public sample documents
    DEMO_INDEX_DIR: str = "./demo_index"

    # Demo RAG — crime/case documents (separate index)
    CRIME_INDEX_DIR: str = "./crime_demo_index"
    CRIME_DOCS_DIR: str = "./CRIME AND POLICE DOCUMENTS"

    # Source categories: public | crime_case_demo | sop | legal | training
    SOURCE_CATEGORIES: List[str] = [
        "public",
        "crime_case_demo",
        "sop",
        "legal",
        "training",
    ]

    RAG_TOP_K: int = 5
    RAG_CHUNK_SIZE: int = 512
    RAG_CHUNK_OVERLAP: int = 64

    # Audit
    AUDIT_LOG_ENABLED: bool = True
    AUDIT_LOG_DIR: str = "./logs/audit"

    def warn_defaults(self):
        """Log warnings for insecure default values in production."""
        if self.APP_ENV == "production":
            if not self.GROQ_API_KEY:
                logger.warning("GROQ_API_KEY is not set!")


settings = Settings()
