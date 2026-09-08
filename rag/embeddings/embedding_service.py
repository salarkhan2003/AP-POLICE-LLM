"""Embedding service for RAG."""

from abc import ABC, abstractmethod
import numpy as np


class EmbeddingService(ABC):
    """Abstract base class for embedding services."""

    @abstractmethod
    async def embed(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for texts.

        Args:
            texts: List of texts to embed.

        Returns:
            List of embedding vectors.
        """
        ...

    @abstractmethod
    async def embed_query(self, query: str) -> list[float]:
        """Generate embedding for a query.

        Args:
            query: Query text.

        Returns:
            Embedding vector.
        """
        ...

    @abstractmethod
    def dimension(self) -> int:
        """Get embedding dimension.

        Returns:
            Dimension of embedding vectors.
        """
        ...


class SentenceTransformerEmbedding(EmbeddingService):
    """Embedding service using sentence-transformers."""

    def __init__(self, model_name: str = None):
        """Initialize embedding service.

        Args:
            model_name: Name of the sentence-transformer model.
                        Defaults to settings.EMBEDDING_MODEL.
        """
        if model_name is None:
            from backend.app.core.config import settings
            model_name = settings.EMBEDDING_MODEL
        self.model_name = model_name
        self._model = None
        self._dimension = None

    def _load_model(self):
        """Lazy load the model."""
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
                self._model = SentenceTransformer(self.model_name)
                # Get actual dimension from model
                self._dimension = self._model.get_sentence_embedding_dimension()
            except ImportError:
                raise ImportError(
                    "sentence-transformers not installed. "
                    "Install with: pip install sentence-transformers"
                )

    async def embed(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings using sentence-transformers.

        Args:
            texts: List of texts to embed.

        Returns:
            List of embedding vectors.
        """
        self._load_model()
        
        # Generate embeddings
        embeddings = self._model.encode(texts, convert_to_numpy=True)
        
        # Convert to list of lists
        return embeddings.tolist()

    async def embed_query(self, query: str) -> list[float]:
        """Generate embedding for a query.

        Args:
            query: Query text.

        Returns:
            Embedding vector.
        """
        results = await self.embed([query])
        return results[0]

    def dimension(self) -> int:
        """Get embedding dimension.

        Returns:
            Dimension of embedding vectors.
        """
        self._load_model()
        return self._dimension
