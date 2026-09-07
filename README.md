# AP Police LLM

**Secure AI Copilot for Andhra Pradesh Police**

---

## Project Status

> **Phase 2: Real Local LLM Integration**
> This repository implements a complete local RAG pipeline with real LLM generation using Qwen3-1.7B.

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
┌─────────────────────────────────────────────────────────┐
│                      OFFICER / USER                     │
└─────────────────────────┬───────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│                     AI COPILOT                          │
│                    (Frontend)                           │
└─────────────────────────┬───────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│                    BACKEND API                          │
│                   (FastAPI)                             │
└─────────────────────────┬───────────────────────────────┘
                          │
          ┌───────────────┼───────────────┐
          │               │               │
          ▼               ▼               ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│  Embedding   │ │  Retrieval   │ │     LLM      │
│   Service    │ │   Service    │ │   Provider   │
└──────────────┘ └──────────────┘ └──────────────┘
          │               │               │
          ▼               ▼               ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│    pgvector  │ │   Citation   │ │   Prompt     │
│  (PostgreSQL)│ │   Tracker    │ │   Builder    │
└──────────────┘ └──────────────┘ └──────────────┘
```

### RAG Pipeline

```
Document → Parsing → Cleaning → Chunking → Embeddings → pgvector
                                                          ↓
User Query → Embedding → Retrieval → Reranking → LLM → Cited Response
```

## Quick Start

### Prerequisites

- Python 3.12+
- Node.js 18+
- Docker & Docker Compose
- Git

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

# Install additional RAG dependencies
pip install pymupdf python-docx sentence-transformers asyncpg pgvector torch transformers

# Copy environment configuration
cp .env.example .env
# Edit .env with your settings (especially POSTGRES_PASSWORD)

# Start PostgreSQL with pgvector
docker-compose -f deployment/compose/docker-compose.yml up -d

# Initialize database and ingest sample documents
python -m rag.ingestion.ingest --input data/public/ --initialize-db

# Start backend server
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Start frontend (in a separate terminal)
cd frontend
npm install
npm run dev
```

### Windows Setup

```powershell
# Create virtual environment
python -m venv .venv
.venv\Scripts\Activate.ps1

# Install dependencies
pip install -e ".[dev]"
pip install pymupdf python-docx sentence-transformers asyncpg pgvector torch transformers

# Start PostgreSQL
docker-compose -f deployment/compose/docker-compose.yml up -d

# Initialize database
python -m rag.ingestion.ingest --input data/public/ --initialize-db

# Start backend
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Start frontend
cd frontend
npm install
npm run dev
```

## Usage

### Ingest Documents

```bash
# Ingest all documents from data/public/
python -m rag.ingestion.ingest --input data/public/

# Ingest a specific file
python -m rag.ingestion.ingest --input data/public/sample/ap_police_sop_manual.txt

# Initialize database (first time only)
python -m rag.ingestion.ingest --input data/public/ --initialize-db
```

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
make test           # Run all tests
make lint           # Run linter
make format         # Format code
make docker-up      # Start Docker services
make docker-down    # Stop Docker services
```

## Configuration

### Environment Variables

Key configuration in `.env`:

```env
# Database
DATABASE_URL=postgresql+asyncpg://ap_user:CHANGE-ME@localhost:5432/ap_police_llm

# Embeddings
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
EMBEDDING_DIMENSION=384

# RAG
RAG_TOP_K=5
RAG_CHUNK_SIZE=512
RAG_CHUNK_OVERLAP=64

# LLM Configuration
LLM_PROVIDER=qwen_local
LLM_MODEL=Qwen/Qwen3-1.7B
LLM_DEVICE=auto
LOCAL_MODEL_4BIT=true
MAX_NEW_TOKENS=2048
TEMPERATURE=0.7
TOP_P=0.9
```

### LLM Configuration

The system supports three LLM providers:

1. **Qwen Local** (`LLM_PROVIDER=qwen_local`) — **Recommended**
   - Uses local Qwen model with 4-bit quantization
   - Automatic CUDA/CPU fallback
   - Lazy loads model on first query
   - Requires: `pip install transformers torch accelerate bitsandbytes`

2. **HuggingFace** (`LLM_PROVIDER=huggingface`)
   - Uses local Hugging Face models (no quantization)
   - Auto-detects CUDA/MPS/CPU

3. **Mock** (`LLM_PROVIDER=mock`)
   - Returns placeholder responses
   - For testing without GPU

### Device Detection

The system automatically detects the best available device:
- **CUDA** (NVIDIA GPU) - Best performance
- **MPS** (Apple Silicon) - Good performance on Mac
- **CPU** - Works everywhere, slower

### Configuration Files

- `.env` - Environment variables (not committed)
- `.env.example` - Environment template
- `pyproject.toml` - Python project configuration
- `frontend/package.json` - Frontend dependencies

## Project Structure

```
ap-police-llm/
├── backend/            # FastAPI backend
│   ├── app/
│   │   ├── api/        # API endpoints
│   │   ├── core/       # Configuration
│   │   ├── llm/        # LLM providers
│   │   └── services/   # Business logic
│   └── tests/
├── data/               # Data directories
│   └── public/         # Public documents
├── deployment/         # Docker configurations
├── docs/               # Documentation
├── evaluation/         # Evaluation framework
├── frontend/           # Next.js frontend
├── preprocessing/      # Data preprocessing
├── rag/                # RAG pipeline
│   ├── ingestion/      # Document ingestion
│   ├── embeddings/     # Embedding services
│   ├── vector_store/   # pgvector storage
│   ├── retrieval/      # Document retrieval
│   ├── reranking/      # Result reranking
│   ├── generation/     # Prompt construction
│   └── citations/      # Citation tracking
└── training/           # Model training
```

## API Endpoints

### System

- `GET /health` - Health check
- `GET /version` - Version information

### Copilot

- `POST /api/copilot/query` - Query the AI copilot
- `GET /api/copilot/conversations` - List conversations
- `GET /api/copilot/model/info` - Get LLM model information

## Documentation

Detailed documentation is available in the `docs/` directory:

- [Architecture](docs/architecture.md) - System architecture and design
- [RAG Strategy](docs/rag-strategy.md) - Retrieval-Augmented Generation design
- [Model Strategy](docs/model-strategy.md) - LLM selection and fine-tuning approach
- [Security](docs/security.md) - Security policies and threat model
- [API Design](docs/api-design.md) - API endpoint specifications

## Testing

```bash
# Run all unit tests
pytest tests/test_rag_components.py -v

# Run local Qwen3 test (standalone, requires model download first time)
python test_qwen.py

# Run integration tests (requires model + database)
RUN_LLM_INTEGRATION_TESTS=true pytest tests/test_rag_components.py -v

# Check LLM configuration
python -m backend.app.llm_info
```

## Current Limitations

1. **Model Loading Time**: First query may take 30-60 seconds to load the model
2. **GTX 1650 (4GB VRAM)**: Works with 4-bit quantization; longer prompts may cause OOM
3. **No Authentication**: Authentication is not yet implemented. The API is open for testing.
4. **Limited Document Types**: Currently supports PDF, DOCX, and TXT. More formats can be added.
5. **Basic Chunking**: Uses fixed-size chunking. Semantic chunking can be improved.
6. **Single Embedding Model**: Uses all-MiniLM-L6-v2. Better models available for production.

## Next Steps

1. **Add Authentication**: Implement JWT-based authentication
2. **Improve Chunking**: Add semantic chunking with section awareness
3. **Add Reranking**: Implement cross-encoder reranking
4. **Fine-tuning**: Fine-tune LLM on AP Police domain data (Phase 3)
5. **Evaluation**: Run comprehensive evaluation benchmarks
6. **UI Improvements**: Add conversation history and document upload

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

Proprietary - For authorized AP Police research use only.

---

> **Important:** This is a research prototype. Always verify information from official sources. This system must comply with all applicable Indian laws and police regulations.
