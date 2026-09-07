"""Preprocessing configuration settings."""

from pydantic_settings import BaseSettings


class PreprocessingConfig(BaseSettings):
    """Configuration for preprocessing pipeline."""

    model_config = {"env_prefix": "PREPROCESSING_", "env_file": ".env"}

    # Chunking settings
    chunk_size: int = 512
    chunk_overlap: int = 64

    # Cleaning settings
    min_text_length: int = 10
    max_text_length: int = 100_000

    # Anonymization settings
    pii_detection_enabled: bool = True
    anonymization_level: str = "standard"  # standard, strict

    # Validation settings
    validation_strict: bool = False

    # Supported formats
    supported_formats: list[str] = ["pdf", "docx", "txt", "md"]


settings = PreprocessingConfig()
