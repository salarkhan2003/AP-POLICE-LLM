"""LLM service abstraction."""

from abc import ABC, abstractmethod
from typing import AsyncIterator


class LLMService(ABC):
    """Abstract base class for LLM services.

    Provides a unified interface for different LLM providers.
    """

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        max_tokens: int = 4096,
        temperature: float = 0.1,
        **kwargs,
    ) -> str:
        """Generate text from prompt.

        Args:
            prompt: Input prompt.
            max_tokens: Maximum tokens to generate.
            temperature: Sampling temperature.

        Returns:
            Generated text.
        """
        ...

    @abstractmethod
    async def generate_stream(
        self,
        prompt: str,
        max_tokens: int = 4096,
        temperature: float = 0.1,
        **kwargs,
    ) -> AsyncIterator[str]:
        """Stream generated text.

        Args:
            prompt: Input prompt.
            max_tokens: Maximum tokens to generate.
            temperature: Sampling temperature.

        Yields:
            Generated text chunks.
        """
        ...

    @abstractmethod
    def count_tokens(self, text: str) -> int:
        """Count tokens in text.

        Args:
            text: Input text.

        Returns:
            Number of tokens.
        """
        ...


class LocalLLMService(LLMService):
    """Local LLM service using Hugging Face.

    TODO: Implement local LLM inference:
    - Load model and tokenizer
    - Handle generation
    - Support streaming
    - Manage GPU memory
    """

    def __init__(self, model_name: str, device: str = "cpu"):
        self.model_name = model_name
        self.device = device
        self._model = None
        self._tokenizer = None

    async def generate(
        self,
        prompt: str,
        max_tokens: int = 4096,
        temperature: float = 0.1,
        **kwargs,
    ) -> str:
        """Generate text using local model.

        TODO: Implement local generation
        """
        raise NotImplementedError(
            "Local LLM service not yet implemented. "
            "Load model using transformers library."
        )

    async def generate_stream(
        self,
        prompt: str,
        max_tokens: int = 4096,
        temperature: float = 0.1,
        **kwargs,
    ) -> AsyncIterator[str]:
        """Stream text from local model.

        TODO: Implement streaming generation
        """
        raise NotImplementedError("Streaming not yet implemented")

    def count_tokens(self, text: str) -> int:
        """Count tokens.

        TODO: Implement token counting
        """
        # Rough estimate
        return len(text.split())
