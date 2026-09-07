# RAG Module

## Overview

The RAG (Retrieval-Augmented Generation) module provides document ingestion, embedding, storage, retrieval, and generation capabilities. It is the primary mechanism for providing the AP Police LLM with access to current, factual police knowledge.

## Structure

```
rag/
├── README.md
├── __init__.py
├── ingestion/
│   ├── __init__.py
│   └── pipeline.py         # Document ingestion pipeline
├── parsing/
│   ├── __init__.py
│   └── document_parser.py  # Document parsing
├── chunking/
│   ├── __init__.py
│   └── text_chunker.py     # Text chunking for RAG
├── embeddings/
│   ├── __init__.py
│   └── embedding_service.py # Embedding generation
├── vector_store/
│   ├── __init__.py
│   └── pgvector_store.py   # pgvector storage
├── retrieval/
│   ├── __init__.py
│   └── retrieval_service.py # Document retrieval
├── reranking/
│   ├── __init__.py
│   └── reranker.py         # Result reranking
├── generation/
│   ├── __init__.py
│   └── prompt_builder.py   # Prompt construction
├── citations/
│   ├── __init__.py
│   └── citation_tracker.py # Source citation tracking
└── tests/
    ├── __init__.py
    └── test_rag_pipeline.py
```

## Pipeline

```
Documents → Ingestion → Parsing → Chunking → Embeddings → Vector Store
                                                                  ↓
User Query → Embedding → Retrieval → Authorization Filter → Reranker → LLM → Cited Response
```

## Interfaces

### Document Ingestion

```python
class DocumentIngestionPipeline:
    """Pipeline for ingesting documents into the RAG system."""

    async def ingest(self, document_path: str, metadata: dict) -> str:
        """Ingest a document.

        Args:
            document_path: Path to document file.
            metadata: Document metadata.

        Returns:
            Document ID.
        """
        ...
```

### Embedding Service

```python
class EmbeddingService:
    """Service for generating embeddings."""

    async def embed(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for texts.

        Args:
            texts: List of texts to embed.

        Returns:
            List of embedding vectors.
        """
        ...

    async def embed_query(self, query: str) -> list[float]:
        """Generate embedding for a query.

        Args:
            query: Query text.

        Returns:
            Embedding vector.
        """
        ...
```

### Vector Store

```python
class VectorStore:
    """Interface for vector storage."""

    async def add(self, chunks: list[dict]) -> None:
        """Add chunks to vector store.

        Args:
            chunks: List of chunk dictionaries with embeddings.
        """
        ...

    async def search(
        self,
        query_embedding: list[float],
        top_k: int = 5,
        filters: dict | None = None,
    ) -> list[dict]:
        """Search for similar chunks.

        Args:
            query_embedding: Query embedding vector.
            top_k: Number of results to return.
            filters: Optional metadata filters.

        Returns:
            List of matching chunks with scores.
        """
        ...
```

### Retrieval Service

```python
class RetrievalService:
    """Service for retrieving relevant documents."""

    async def retrieve(
        self,
        query: str,
        user_role: str,
        top_k: int = 5,
        filters: dict | None = None,
    ) -> list[dict]:
        """Retrieve relevant documents.

        Args:
            query: User query.
            user_role: User's role for authorization filtering.
            top_k: Number of results.
            filters: Optional filters.

        Returns:
            List of retrieved chunks with metadata.
        """
        ...
```

### Reranker

```python
class Reranker:
    """Service for reranking retrieval results."""

    async def rerank(
        self,
        query: str,
        chunks: list[dict],
        top_n: int = 5,
    ) -> list[dict]:
        """Rerank chunks by relevance.

        Args:
            query: Original query.
            chunks: Retrieved chunks.
            top_n: Number of results to return.

        Returns:
            Reranked chunks.
        """
        ...
```

### Citation Tracker

```python
class CitationTracker:
    """Track source citations for responses."""

    def add_citation(self, chunk: dict, response_text: str) -> dict:
        """Add a citation for a chunk.

        Args:
            chunk: Source chunk.
            response_text: Generated response text.

        Returns:
            Citation dictionary.
        """
        ...
```

## Vector Store Schema

### Documents Table

```sql
CREATE TABLE documents (
    id UUID PRIMARY KEY,
    title TEXT NOT NULL,
    document_type TEXT NOT NULL,
    department TEXT,
    version TEXT,
    issue_date DATE,
    effective_date DATE,
    jurisdiction TEXT,
    language TEXT,
    classification TEXT NOT NULL,
    source TEXT,
    ingestion_date TIMESTAMP DEFAULT NOW(),
    checksum TEXT
);
```

### Chunks Table

```sql
CREATE TABLE chunks (
    id UUID PRIMARY KEY,
    document_id UUID REFERENCES documents(id),
    chunk_index INTEGER NOT NULL,
    content TEXT NOT NULL,
    embedding vector(384),  -- or 1024 for larger models
    metadata JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);
```

## Authorization Filtering

Retrieval must filter results by user authorization:

```sql
SELECT * FROM chunks
WHERE document_id IN (
    SELECT id FROM documents
    WHERE classification <= $user_classification
)
ORDER BY embedding <=> $query_embedding
LIMIT $top_k;
```

## Configuration

```yaml
# RAG configuration
rag:
  embedding_model: "sentence-transformers/all-MiniLM-L6-v2"
  embedding_dimension: 384
  chunk_size: 512
  chunk_overlap: 64
  top_k: 5
  rerank_enabled: false
  vector_store:
    host: localhost
    port: 5432
    database: ap_police_llm
```

## Usage

```python
from rag.ingestion.pipeline import DocumentIngestionPipeline
from rag.retrieval.retrieval_service import RetrievalService

# Ingest document
pipeline = DocumentIngestionPipeline()
doc_id = await pipeline.ingest(
    "document.pdf",
    metadata={"classification": "internal", "document_type": "sop"}
)

# Retrieve documents
service = RetrievalService()
results = await service.retrieve(
    query="What is the procedure for filing an FIR?",
    user_role="si",
    top_k=5
)
```

## TODO

- [ ] Implement pgvector integration
- [ ] Add sentence-transformers embedding service
- [ ] Create authorization-filtered retrieval
- [ ] Implement reranking with cross-encoder
- [ ] Add citation tracking
- [ ] Create batch ingestion pipeline
- [ ] Add Telugu embedding support
- [ ] Implement hybrid search (keyword + semantic)
