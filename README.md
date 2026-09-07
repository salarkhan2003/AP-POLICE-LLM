# AP Police LLM

**Secure AI Copilot for Andhra Pradesh Police**

---

## Project Status

> **Phase 3: Demo with Groq API + FAISS RAG**
> Fast cloud inference via Groq API. Local FAISS vector index for RAG. No Docker, no PostgreSQL, no GPU required.

---

## Overview

AP Police LLM is a research project exploring the design and development of a secure, domain-adapted AI copilot for authorized Andhra Pradesh Police personnel.

The system assists with:

- Police knowledge search and retrieval
- SOP and circular search
- Legal reference assistance
- Document intelligence

## Architecture

```
User → Next.js Copilot UI → FastAPI → Demo RAG (FAISS) → Prompt Builder → Groq API → Answer + Citations
```

### Demo RAG Pipeline

```
data/public/*.txt → Chunking → Embeddings (sentence-transformers) → FAISS Index
                                                                      ↓
User Query → Embedding → FAISS Search → Prompt Builder → Groq API → Cited Response
```

## Quick Start

### Prerequisites

- Python 3.12+
- Node.js 18+
- A Groq API key (free at https://console.groq.com)

### Setup

```bash
# Clone the repository
git clone <repository-url>
cd ap-police-llm

# Create virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/Mac

# Install dependencies
pip install -e ".[dev]"

# Copy environment configuration
cp .env.example .env

# Edit .env and set your Groq API key:
# GROQ_API_KEY=gsk_...

# Build the demo FAISS index from sample documents
python -m rag.ingestion.demo_ingest

# Start backend server
python -m uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000

# Start frontend (in a separate terminal)
cd frontend
npm install
npm run dev
```

### What You Need

| Requirement | Needed? |
|-------------|---------|
| Python 3.12+ | Yes |
| Groq API key | Yes (free) |
| Node.js 18+ | Yes (for frontend) |
| Docker | **No** |
| PostgreSQL | **No** |
| NVIDIA GPU | **No** |
| Qwen model download | **No** |

### Query the API

```bash
# Query the copilot
curl -X POST http://localhost:8000/api/copilot/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is an FIR?", "top_k": 5}'

# Health check
curl http://localhost:8000/health

# Get model info
curl http://localhost:8000/api/copilot/model/info
```

### Development Commands

```bash
make help           # Show all available commands
make ingest         # Build FAISS demo index
make test           # Run all tests
make lint           # Run linter
make format         # Format code
```

## Configuration

### Environment Variables

Key configuration in `.env`:

```env
# LLM (Groq API)
LLM_PROVIDER=groq
GROQ_MODEL=llama-3.1-8b-instant
GROQ_API_KEY=gsk_...

# Embeddings (local, no API key)
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# Demo RAG
DEMO_INDEX_DIR=./demo_index
RAG_TOP_K=5
```

### LLM Provider

The system uses Groq API for fast cloud inference:

- **Groq** (`LLM_PROVIDER=groq`) — Fast, free tier available
  - Models: `llama-3.1-8b-instant`, `llama-3.3-70b-versatile`, `mixtral-8x7b-32768`
  - Free: 30 requests/minute
  - API key: https://console.groq.com

### Demo RAG

The demo uses FAISS for local vector search:

1. Documents in `data/public/` are chunked and embedded
2. Embeddings are stored in a FAISS index (`demo_index/`)
3. At query time, relevant chunks are retrieved and sent to Groq with the prompt
4. Groq generates a cited response

**To add more documents:** Place `.txt` files in `data/public/` and run `python -m rag.ingestion.demo_ingest`.

## Project Structure

```
ap-police-llm/
├── backend/            # FastAPI backend
│   ├── app/
│   │   ├── api/        # API endpoints (copilot, health)
│   │   ├── core/       # Configuration
│   │   └── llm/        # LLM providers (Groq, Mock)
├── data/
│   └── public/         # Sample documents (.txt)
├── rag/                # RAG pipeline
│   ├── ingestion/      # Document ingestion (demo_ingest.py)
│   ├── embeddings/     # Sentence-transformers embeddings
│   ├── vector_store/   # FAISS vector store (demo)
│   ├── retrieval/      # Document retrieval
│   ├── reranking/      # Result reranking
│   ├── generation/     # Prompt construction
│   └── citations/      # Citation tracking
├── preprocessing/      # Data preprocessing
├── frontend/           # Next.js frontend
├── tests/              # Test suite
└── docs/               # Documentation
```

## Testing

```bash
# Run all unit tests
pytest tests/ -v

# Run RAG-specific tests
pytest tests/test_rag_components.py -v

# Run end-to-end demo test
python tests/test_end_to_end.py
```

## Security

- **API key is backend-only** — never exposed to the frontend or browser
- **No sensitive data sent to Groq** — only public/sample documents used in demo
- `.env` is excluded from Git via `.gitignore`

## Documentation

- [Architecture](docs/architecture.md)
- [RAG Strategy](docs/rag-strategy.md)
- [Model Strategy](docs/model-strategy.md)
- [Security](docs/security.md)

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Proprietary — For authorized AP Police research use only.

---

> **Important:** This is a research prototype. Always verify information from official sources. This system must comply with all applicable Indian laws and police regulations.
