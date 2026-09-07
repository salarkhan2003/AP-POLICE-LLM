# Preprocessing Module

## Overview

The preprocessing module handles data ingestion, cleaning, anonymization, and preparation for training and RAG pipelines. It provides extensible interfaces for each processing stage.

## Structure

```
preprocessing/
├── README.md
├── __init__.py
├── config/
│   ├── __init__.py
│   └── settings.py
├── loaders/
│   ├── __init__.py
│   ├── base.py           # DocumentLoader interface
│   ├── pdf_loader.py     # PDF document loader
│   ├── docx_loader.py    # Word document loader
│   └── text_loader.py    # Plain text loader
├── cleaning/
│   ├── __init__.py
│   ├── base.py           # TextCleaner interface
│   └── text_cleaner.py   # Text cleaning implementation
├── anonymization/
│   ├── __init__.py
│   ├── base.py           # PIIRedactor interface
│   ├── detector.py       # PII detection
│   └── redactor.py       # PII redaction
├── chunking/
│   ├── __init__.py
│   ├── base.py           # DocumentChunker interface
│   ├── fixed_size.py     # Fixed-size chunking
│   └── semantic.py       # Semantic chunking
├── metadata/
│   ├── __init__.py
│   ├── base.py           # MetadataExtractor interface
│   └── extractor.py      # Metadata extraction
├── validation/
│   ├── __init__.py
│   ├── base.py           # DatasetValidator interface
│   └── validator.py      # Validation implementation
└── tests/
    ├── __init__.py
    ├── test_loaders.py
    ├── test_cleaning.py
    ├── test_anonymization.py
    ├── test_chunking.py
    └── test_metadata.py
```

## Interfaces

### DocumentLoader

```python
from abc import ABC, abstractmethod
from typing import Any

class DocumentLoader(ABC):
    """Base interface for document loaders."""

    @abstractmethod
    def load(self, file_path: str) -> dict[str, Any]:
        """Load a document from file path.

        Args:
            file_path: Path to the document file.

        Returns:
            Dictionary containing document content and metadata.
        """
        ...

    @abstractmethod
    def supported_formats(self) -> list[str]:
        """Return list of supported file extensions."""
        ...
```

### TextCleaner

```python
class TextCleaner(ABC):
    """Base interface for text cleaners."""

    @abstractmethod
    def clean(self, text: str) -> str:
        """Clean and normalize text.

        Args:
            text: Raw text to clean.

        Returns:
            Cleaned and normalized text.
        """
        ...
```

### PIIRedactor

```python
class PIIRedactor(ABC):
    """Base interface for PII detection and redaction."""

    @abstractmethod
    def detect(self, text: str) -> list[dict]:
        """Detect PII in text.

        Args:
            text: Text to scan for PII.

        Returns:
            List of detected PII items with locations and types.
        """
        ...

    @abstractmethod
    def redact(self, text: str, detections: list[dict] | None = None) -> str:
        """Redact PII from text.

        Args:
            text: Text to redact PII from.
            detections: Pre-computed detections (optional).

        Returns:
            Text with PII redacted.
        """
        ...
```

### DocumentChunker

```python
class DocumentChunker(ABC):
    """Base interface for document chunking."""

    @abstractmethod
    def chunk(
        self,
        text: str,
        chunk_size: int = 512,
        chunk_overlap: int = 64,
    ) -> list[dict]:
        """Split text into chunks.

        Args:
            text: Text to chunk.
            chunk_size: Maximum tokens per chunk.
            chunk_overlap: Overlap between chunks.

        Returns:
            List of chunk dictionaries with text and metadata.
        """
        ...
```

### MetadataExtractor

```python
class MetadataExtractor(ABC):
    """Base interface for metadata extraction."""

    @abstractmethod
    def extract(self, content: dict, file_path: str) -> dict:
        """Extract metadata from document content.

        Args:
            content: Document content dictionary.
            file_path: Original file path.

        Returns:
            Dictionary of extracted metadata.
        """
        ...
```

### DatasetValidator

```python
class DatasetValidator(ABC):
    """Base interface for dataset validation."""

    @abstractmethod
    def validate(self, dataset: dict) -> tuple[bool, list[str]]:
        """Validate a dataset.

        Args:
            dataset: Dataset dictionary to validate.

        Returns:
            Tuple of (is_valid, list_of_errors).
        """
        ...
```

## Usage

```python
from preprocessing.loaders.pdf_loader import PDFLoader
from preprocessing.cleaning.text_cleaner import TextCleaner
from preprocessing.anonymization.redactor import PIIRedactor
from preprocessing.chunking.semantic import SemanticChunker

# Load document
loader = PDFLoader()
doc = loader.load("document.pdf")

# Clean text
cleaner = TextCleaner()
cleaned_text = cleaner.clean(doc["content"])

# Redact PII
redactor = PIIRedactor()
safe_text = redactor.redact(cleaned_text)

# Chunk document
chunker = SemanticChunker()
chunks = chunker.chunk(safe_text)
```

## Configuration

Preprocessing settings are in `config/settings.py`:

```python
from preprocessing.config.settings import PreprocessingConfig

config = PreprocessingConfig()
print(config.chunk_size)  # Default: 512
print(config.chunk_overlap)  # Default: 64
```

## Testing

```bash
cd preprocessing
pytest tests/ -v
```

## TODO

- [ ] Implement PDF loader with PyMuPDF or pdfplumber
- [ ] Implement DOCX loader with python-docx
- [ ] Implement text cleaning with regex and Unicode normalization
- [ ] Integrate PII detection library (e.g., Presidio)
- [ ] Implement semantic chunking with sentence transformers
- [ ] Add Telugu text processing support
- [ ] Create validation rules for police data formats
- [ ] Add batch processing capabilities
