"""LLM provider abstraction."""

import os
from abc import ABC, abstractmethod
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class LLMProvider(ABC):
    """Abstract base class for LLM providers."""

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        max_tokens: int = 4096,
        temperature: float = 0.1,
        top_p: float = 0.9,
        stop: Optional[list[str]] = None,
        **kwargs,
    ) -> str:
        """Generate text from prompt."""
        ...

    @abstractmethod
    def count_tokens(self, text: str) -> int:
        """Count tokens in text."""
        ...

    @abstractmethod
    def get_model_info(self) -> dict:
        """Get information about the current model."""
        ...

    @abstractmethod
    def is_loaded(self) -> bool:
        """Check if provider is ready for inference."""
        ...


class GroqLLMProvider(LLMProvider):
    """Groq API provider for fast cloud inference.

    Uses the official Groq Python SDK. API key is read from
    GROQ_API_KEY env var and never exposed to the frontend.
    """

    def __init__(
        self,
        model: Optional[str] = None,
        api_key: Optional[str] = None,
        max_new_tokens: int = 2048,
        temperature: float = 0.7,
        top_p: float = 0.9,
    ):
        self.model = model or os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
        self.api_key = api_key or os.getenv("GROQ_API_KEY", "")
        self.max_new_tokens = max_new_tokens
        self.temperature = temperature
        self.top_p = top_p
        self._client = None
        self._loaded = False

        if not self.api_key:
            logger.warning("GROQ_API_KEY not set — Groq provider will fail on generate()")

        logger.info(f"GroqLLMProvider initialized: model={self.model}")

    def _get_client(self):
        """Lazy-load the Groq client."""
        if self._client is None:
            if not self.api_key:
                raise RuntimeError("GROQ_API_KEY is not set. Add it to your .env file.")
            from groq import Groq
            self._client = Groq(api_key=self.api_key)
            self._loaded = True
            logger.info("Groq client initialized successfully")
        return self._client

    async def generate(
        self,
        prompt: str,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None,
        stop: Optional[list[str]] = None,
        **kwargs,
    ) -> str:
        """Generate text via Groq API.

        Args:
            prompt: The full prompt (system + context + query).
            max_tokens: Max tokens to generate.
            temperature: Sampling temperature.
            top_p: Top-p sampling parameter.
            stop: Stop sequences.

        Returns:
            Generated text.
        """
        client = self._get_client()

        max_tokens = max_tokens or self.max_new_tokens
        temperature = temperature if temperature is not None else self.temperature
        top_p = top_p if top_p is not None else self.top_p

        response = client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=max_tokens,
            temperature=temperature,
            top_p=top_p,
            stop=stop or None,
        )

        return response.choices[0].message.content.strip()

    def count_tokens(self, text: str) -> int:
        """Approximate token count (words * 1.3)."""
        return int(len(text.split()) * 1.3)

    def get_model_info(self) -> dict:
        return {
            "provider": "groq",
            "model": self.model,
            "device": "cloud",
            "loaded": self._loaded,
            "max_new_tokens": self.max_new_tokens,
            "temperature": self.temperature,
            "top_p": self.top_p,
        }

    def is_loaded(self) -> bool:
        return self._loaded


class MockLLMProvider(LLMProvider):
    """Mock LLM provider for testing."""

    def __init__(self, response: str = "This is a mock response. The LLM is not connected."):
        self.response = response
        self._loaded = True

    async def generate(
        self,
        prompt: str,
        max_tokens: int = 4096,
        temperature: float = 0.1,
        top_p: float = 0.9,
        stop: Optional[list[str]] = None,
        **kwargs,
    ) -> str:
        return self.response

    def count_tokens(self, text: str) -> int:
        return len(text.split())

    def get_model_info(self) -> dict:
        return {
            "provider": "mock",
            "model": "mock-model",
            "device": "cpu",
            "loaded": True,
        }

    def is_loaded(self) -> bool:
        return True


def create_llm_provider(
    provider_type: Optional[str] = None,
    **kwargs,
) -> LLMProvider:
    """Factory function to create LLM provider.

    Args:
        provider_type: Provider type (groq, mock). If None, reads from env.
        **kwargs: Additional arguments for provider.

    Returns:
        LLMProvider instance.
    """
    if provider_type is None:
        provider_type = os.getenv("LLM_PROVIDER", "mock")

    if provider_type == "groq":
        return GroqLLMProvider(**kwargs)
    else:
        return MockLLMProvider()
