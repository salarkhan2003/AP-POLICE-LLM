"""Document loaders module."""

from preprocessing.loaders.base import DocumentLoader
from preprocessing.loaders.text_loader import TextLoader

__all__ = ["DocumentLoader", "TextLoader"]
