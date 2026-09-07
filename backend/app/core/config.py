"""Application configuration."""

import os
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

    # Database
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "ap_police_llm"
    POSTGRES_USER: str = "ap_user"
    POSTGRES_PASSWORD: str = "CHANGE-ME"
    DATABASE_URL: str = ""

    # JWT
    JWT_SECRET_KEY: str = "CHANGE-ME-TO-A-RANDOM-SECRET"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_MINUTES: int = 60

    # LLM Configuration
    LLM_PROVIDER: str = "mock"  # qwen_local | huggingface | mock
    LLM_MODEL: str = "Qwen/Qwen3-1.7B"
    LLM_DEVICE: str = "auto"  # auto | cpu | cuda | mps
    LOCAL_MODEL_4BIT: bool = True
    MAX_NEW_TOKENS: int = 2048
    TEMPERATURE: float = 0.7
    TOP_P: float = 0.9

    # HuggingFace
    HF_HOME: str = "./hf_cache"
    HF_TOKEN: str = ""

    # Supabase
    SUPABASE_URL: str = ""
    SUPABASE_ANON_KEY: str = ""
    SUPABASE_SERVICE_ROLE_KEY: str = ""

    # Embeddings
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    EMBEDDING_DIMENSION: int = 384

    # RAG
    RAG_TOP_K: int = 5
    RAG_RERANK_ENABLED: bool = False
    RAG_CHUNK_SIZE: int = 512
    RAG_CHUNK_OVERLAP: int = 64

    # Audit
    AUDIT_LOG_ENABLED: bool = True
    AUDIT_LOG_DIR: str = "./logs/audit"

    @property
    def database_url(self) -> str:
        """Get database URL."""
        if self.DATABASE_URL:
            return self.DATABASE_URL
        return (
            f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    @property
    def hf_home(self) -> str:
        """Get HuggingFace cache directory, creating it if needed."""
        import os
        path = self.HF_HOME
        os.makedirs(path, exist_ok=True)
        return path

    def warn_defaults(self):
        """Log warnings for insecure default values in production."""
        if self.APP_ENV == "production":
            if self.JWT_SECRET_KEY == "CHANGE-ME-TO-A-RANDOM-SECRET":
                logger.warning("JWT_SECRET_KEY is using default value — set a real secret!")
            if self.POSTGRES_PASSWORD == "CHANGE-ME":
                logger.warning("POSTGRES_PASSWORD is using default value — set a real password!")


settings = Settings()
