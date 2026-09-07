# RAG Strategy

## Overview

Retrieval-Augmented Generation (RAG) is the primary mechanism for providing the AP Police LLM with access to current, factual police knowledge. While fine-tuning adapts model behavior and language, RAG ensures the model has access to:

- Current laws and legal references
- Standard Operating Procedures (SOPs)
- Departmental circulars and orders
- Training materials and manuals
- Jurisdictional information
- Procedural guidelines

**RAG is essential because police knowledge changes frequently and must be current and accurate.**

## Implementation Status

**Phase 2: Real Local LLM Integration** - Implemented

### Implemented Components

| Component | Status | Description |
|-----------|--------|-------------|
| Document Parsing | ✓ | PDF, DOCX, TXT support |
| Text Cleaning | ✓ | Unicode normalization, control char removal |
| Chunking | ✓ | Configurable size and overlap |
| Embeddings | ✓ | sentence-transformers (all-MiniLM-L6-v2) |
| Vector Store | ✓ | PostgreSQL + pgvector |
| Retrieval | ✓ | Cosine similarity search |
| Reranking | ✓ | Noop + CrossEncoder abstraction |
| Prompt Builder | ✓ | Grounded-answer prompting |
| Citations | ✓ | Source tracking and formatting |
| LLM Provider | ✓ | HuggingFace (Qwen3-1.7B) + Mock |
| API Endpoint | ✓ | POST /api/copilot/query |
| Frontend | ✓ | Connected to backend API |
| Tests | ✓ | Unit + integration tests |

## RAG Pipeline

```
Documents
  ↓
┌──────────────┐
│   Parsing    │  Extract text from PDFs, DOCX, TXT
└──────┬───────┘
       ↓
┌──────────────┐
│  Cleaning    │  Normalize text, remove noise
└──────┬───────┘
       ↓
┌──────────────┐
│   Chunking   │  Split into manageable, meaningful chunks
└──────┬───────┘
       ↓
┌──────────────┐
│  Embeddings  │  Convert text to vector representations
└──────┬───────┘
       ↓
┌──────────────┐
│  Vector DB   │  Store embeddings with metadata (pgvector)
└──────┬───────┘
       ↓
┌──────────────────────┐
│ Authorization Filter │  Filter by role/classification
└──────┬───────────────┘
       ↓
┌──────────────┐
│  Retrieval   │  Find relevant chunks for query
└──────┬───────┘
       ↓
┌──────────────┐
│  Reranker    │  Reorder results by relevance
└──────┬───────┘
       ↓
┌──────────────┐
│  Generation  │  LLM generates cited response
└──────────────┘
```

## Component Details

### 1. Document Parsing

**Supported Formats:**
- PDF (via PyMuPDF/fitz)
- DOCX (via python-docx)
- TXT/MD (plain text)

**Implementation:** `preprocessing/loaders/`

```python
from preprocessing.loaders.pdf_loader import PDFLoader
from preprocessing.loaders.docx_loader import DOCXLoader
from preprocessing.loaders.text_loader import TextLoader

# Load PDF
loader = PDFLoader()
doc = loader.load("document.pdf")
# Returns: {content, metadata, format, pages}
```

### 2. Text Cleaning

**Implementation:** `preprocessing/cleaning/text_cleaner.py`

- Unicode normalization (NFC)
- Control character removal
- Whitespace normalization
- Telugu text preservation

### 3. Chunking

**Implementation:** `rag/chunking/text_chunker.py`

**Configuration:**
```python
chunker = RAGTextChunker(
    chunk_size=512,      # Characters per chunk
    chunk_overlap=64,    # Overlap between chunks
)
```

**Features:**
- Word-boundary aware splitting
- Configurable size and overlap
- Metadata preservation
- Page number assignment

### 4. Embeddings

**Implementation:** `rag/embeddings/embedding_service.py`

**Default Model:** `sentence-transformers/all-MiniLM-L6-v2`
- Dimension: 384
- Fast inference on CPU
- Good multilingual support

**Provider Abstraction:**
```python
from rag.embeddings.embedding_service import EmbeddingService

class EmbeddingService(ABC):
    async def embed(self, texts: list[str]) -> list[list[float]]
    async def embed_query(self, query: str) -> list[float]
    def dimension(self) -> int
```

### 5. Vector Store (pgvector)

**Implementation:** `rag/vector_store/pgvector_store.py`

**Schema:**
```sql
CREATE TABLE chunks (
    id VARCHAR(36) PRIMARY KEY,
    document_id VARCHAR(36) NOT NULL,
    chunk_index INTEGER NOT NULL,
    content TEXT NOT NULL,
    embedding vector(384),
    title VARCHAR(500),
    document_type VARCHAR(50),
    page_number INTEGER,
    classification VARCHAR(20),
    created_at TIMESTAMP DEFAULT NOW()
);
```

**Features:**
- IVFFlat index for fast similarity search
- Cosine similarity ranking
- Metadata filtering (classification, document_type, department)
- Document and chunk management

### 6. Retrieval

**Implementation:** `rag/retrieval/retrieval_service.py`

**Process:**
1. Generate query embedding
2. Search vector store with cosine similarity
3. Apply metadata filters
4. Return top-k results

**Filters:**
```python
filters = {
    "classification": "public",
    "document_type": "sop",
    "department": "police",
}
```

### 7. Reranking

**Implementation:** `rag/reranking/reranker.py`

**Options:**
- `NoopReranker` - Returns results as-is (default)
- `CrossEncoderReranker` - Uses cross-encoder model for better ranking

### 8. Prompt Builder

**Implementation:** `rag/generation/prompt_builder.py`

**Grounding Instructions:**
```
You are a helpful assistant for Andhra Pradesh Police personnel.

IMPORTANT INSTRUCTIONS:
1. ONLY use information from the provided context.
2. DO NOT invent or fabricate information.
3. ALWAYS cite sources using [1], [2], etc.
4. If context is insufficient, state: "The provided documents do not contain sufficient information."
5. NEVER fabricate legal citations or official references.
```

### 9. Citations

**Implementation:** `rag/citations/citation_tracker.py`

**Output Format:**
```
Sources:
[1] AP Police SOP Manual (SOP, page 5)
[2] Legal Guidelines (document, page 12)
```

### 10. LLM Provider

**Implementation:** `backend/app/llm/provider.py`

**Providers:**
- `HuggingFaceLLMProvider` - Local inference with Qwen3-1.7B
- `MockLLMProvider` - For testing and development

**Configuration:**
```env
LLM_PROVIDER=huggingface
LLM_MODEL=Qwen/Qwen3-1.7B
LLM_DEVICE=auto
MAX_NEW_TOKENS=2048
TEMPERATURE=0.7
TOP_P=0.9
```

**Features:**
- Lazy loading (model loads on first query)
- Auto-detection of CUDA/MPS/CPU
- Configurable generation parameters
- Stop sequence support
- Token counting

## Database Schema

### Documents Table
```sql
CREATE TABLE documents (
    id VARCHAR(36) PRIMARY KEY,
    title VARCHAR(500) NOT NULL,
    document_type VARCHAR(50) NOT NULL,
    department VARCHAR(100),
    version VARCHAR(20),
    issue_date VARCHAR(20),
    effective_date VARCHAR(20),
    jurisdiction VARCHAR(100),
    language VARCHAR(10) DEFAULT 'en',
    classification VARCHAR(20) DEFAULT 'public',
    source VARCHAR(500),
    file_path VARCHAR(1000),
    file_hash VARCHAR(64),
    created_at TIMESTAMP DEFAULT NOW()
);
```

### Chunks Table
```sql
CREATE TABLE chunks (
    id VARCHAR(36) PRIMARY KEY,
    document_id VARCHAR(36) NOT NULL,
    chunk_index INTEGER NOT NULL,
    content TEXT NOT NULL,
    embedding vector(384),
    title VARCHAR(500),
    document_type VARCHAR(50),
    page_number INTEGER,
    classification VARCHAR(20),
    created_at TIMESTAMP DEFAULT NOW()
);
```

## Usage

### Ingest Documents

```bash
# Ingest all documents
python -m rag.ingestion.ingest --input data/public/

# Initialize database
python -m rag.ingestion.ingest --input data/public/ --initialize-db
```

### Query API

```bash
# Query the copilot
curl -X POST http://localhost:8000/api/copilot/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is an FIR?", "top_k": 5}'

# Get model info
curl http://localhost:8000/api/copilot/model/info
```

### Check LLM Configuration

```bash
# Display LLM info and dependencies
python -m backend.app.llm_info
```

## Quality Metrics

| Metric | Target | Current |
|--------|--------|---------|
| Retrieval Precision@5 | > 80% | TBD |
| Citation Accuracy | > 95% | TBD |
| End-to-end Accuracy | > 85% | TBD |

## Known Limitations

1. **Model Loading Time**: First query may take 1-2 minutes to download and load the model
2. **CPU Performance**: Without GPU, generation is slower (10-30 seconds per response)
3. **No Training**: Model is not fine-tuned on police data
4. **General Knowledge**: Uses general knowledge, not domain-specific
5. **Hallucination Risk**: May still hallucinate despite grounding instructions

## Future Enhancements

1. **Semantic Chunking** - Split at paragraph/section boundaries
2. **Hybrid Search** - Combine keyword and semantic search
3. **Query Expansion** - Reformulate queries for better retrieval
4. **Multi-modal** - Process images and scanned documents
5. **Real-time Updates** - Live document ingestion
6. **Authorization** - Role-based access control
7. **Evaluation** - Comprehensive benchmarking
8. **Fine-tuning** - Fine-tune LLM on AP Police domain data (Phase 3)
