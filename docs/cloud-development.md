# Cloud Development Guide

## Architecture

```
GitHub → Cloud Build → FastAPI Container (GPU runtime) → Qwen3-1.7B
                                        ↓
                          Managed PostgreSQL + pgvector
```

## Local Development

### Prerequisites
- Python 3.12+
- Docker Desktop (for PostgreSQL)
- NVIDIA GPU with CUDA (for Qwen inference)

### Setup
```powershell
# Clone and enter repo
git clone <repo-url>
cd ap-police-llm

# Create virtual environment
python -m venv .venv
.venv\Scripts\Activate.ps1

# Install dependencies
pip install -e ".[dev]"
pip install asyncpg sentence-transformers bitsandbytes accelerate transformers torch

# Start PostgreSQL
docker compose -f deployment/compose/docker-compose.yml up -d postgres

# Copy environment config
cp .env.example .env
# Edit .env with your values

# Start backend
python -m uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

## Git Workflow

1. Create feature branch from `main`
2. Make changes, run tests
3. Commit with descriptive message
4. Push and create PR
5. CI runs tests, builds Docker image

```powershell
git checkout -b feature/my-feature
# ... make changes ...
python -m pytest tests/ -v
git add .
git commit -m "feat: description of change"
git push origin feature/my-feature
```

## Environment Variables

All deployment-specific values are environment-variable driven:

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `APP_ENV` | No | `development` | `development` or `production` |
| `DEBUG` | No | `true` | Enable API docs |
| `DATABASE_URL` | **Yes** | - | PostgreSQL connection string |
| `POSTGRES_HOST` | No | `localhost` | PostgreSQL host |
| `POSTGRES_PORT` | No | `5432` | PostgreSQL port |
| `POSTGRES_DB` | No | `ap_police_llm` | Database name |
| `POSTGRES_USER` | No | `ap_user` | Database user |
| `POSTGRES_PASSWORD` | **Yes** | - | Database password |
| `LLM_PROVIDER` | No | `mock` | `qwen_local`, `huggingface`, or `mock` |
| `LLM_MODEL` | No | `Qwen/Qwen3-1.7B` | HuggingFace model ID |
| `LLM_DEVICE` | No | `auto` | `auto`, `cuda`, `cpu`, `mps` |
| `LOCAL_MODEL_4BIT` | No | `true` | Enable 4-bit quantization |
| `JWT_SECRET_KEY` | **Yes** | - | JWT signing secret |
| `CORS_ORIGINS` | No | `["http://localhost:3000"]` | Allowed frontend origins |
| `HF_TOKEN` | No | - | HuggingFace token for gated models |

**Never commit `.env` files.** Use `.env.example` as template.

## Docker Build

### Backend
```powershell
# Build
docker build -f deployment/docker/Dockerfile.backend -t ap-police-backend .

# Run
docker run -p 8000:8000 \
  -e DATABASE_URL="postgresql+asyncpg://user:pass@host:5432/ap_police_llm" \
  -e LLM_PROVIDER=qwen_local \
  -e JWT_SECRET_KEY="your-secret" \
  ap-police-backend
```

### PostgreSQL (local dev only)
```powershell
docker compose -f deployment/compose/docker-compose.yml up -d postgres
```

## Cloud Deployment Requirements

### GPU Runtime
- **GPU:** NVIDIA T4 or better (4GB+ VRAM)
- **RAM:** 8GB+ system RAM
- **Storage:** 20GB+ (model weights ~3.5GB)
- **CUDA:** 12.x compatible driver

### Managed PostgreSQL
- PostgreSQL 16+
- pgvector extension enabled
- Connection: `postgresql+asyncpg://user:pass@host:5432/ap_police_llm`

### Cloud Platforms (examples)
- **AWS:** ECS + GPU instances (g4dn.xlarge) + RDS PostgreSQL
- **GCP:** Cloud Run + GPU + Cloud SQL
- **Azure:** Container Apps + GPU VMs + Azure Database for PostgreSQL

## Health Check

```bash
GET /health
```

Response:
```json
{
  "status": "healthy",
  "timestamp": "2026-09-07T12:00:00",
  "service": "ap-police-llm-api",
  "version": "0.1.0",
  "environment": "production",
  "checks": {
    "database": "ok",
    "model": "loaded",
    "model_provider": "qwen_local"
  }
}
```

The health endpoint does NOT load the model. It checks:
- Database connectivity
- Whether the model has been loaded (via a flag set after first generation)

## API Testing

```bash
# Health check
curl http://localhost:8000/health

# Query copilot
curl -X POST http://localhost:8000/api/copilot/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is an FIR?", "top_k": 5}'

# Get model info
curl http://localhost:8000/api/copilot/model/info
```

## Frontend Connection

Set `NEXT_PUBLIC_API_URL` in frontend:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Security Precautions

1. **Never commit `.env`** — use `.env.example` as template
2. **Set strong `JWT_SECRET_KEY`** in production
3. **Set strong `POSTGRES_PASSWORD`** in production
4. **Use HTTPS** in production (via reverse proxy or load balancer)
5. **Restrict `CORS_ORIGINS`** to your frontend domain
6. **Restrict `DEBUG`** to `false` in production
7. **Use `HF_TOKEN`** for gated models
8. **Audit logs** are enabled by default — check `AUDIT_LOG_DIR`

## Database Setup

### Local (Docker)
```powershell
docker compose -f deployment/compose/docker-compose.yml up -d postgres
python -m rag.ingestion.ingest --input data/public/ --initialize-db
```

### Cloud (Managed PostgreSQL)
1. Create PostgreSQL instance with pgvector extension
2. Set `DATABASE_URL` environment variable
3. Run: `python -m rag.ingestion.ingest --initialize-db`
4. Ingest documents: `python -m rag.ingestion.ingest --input data/public/`

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `bitsandbytes not available` | Install: `pip install bitsandbytes` |
| `Connection refused` on DB | Start Docker or check managed PG credentials |
| `OOM` on model load | Close other apps, increase page file, or use 4-bit quantization |
| `CORS error` in frontend | Add frontend URL to `CORS_ORIGINS` |
| `model not loading` | Check GPU memory, check `LLM_PROVIDER` env var |
| `HF_HOME not writable` | Mount a volume or set `HF_HOME` to a writable path |

## GPU Cloud Deployment

### Prerequisites
- NVIDIA GPU with CUDA 12.4+ (T4 16GB recommended, A10G/A100 for heavy loads)
- 16GB+ system RAM
- 20GB+ storage (model weights ~3.5GB, plus embedding model)
- NVIDIA Container Toolkit installed on host
- Docker with GPU support (`docker run --gpus all`)

### Build
```powershell
# From repo root
docker build -f deployment/docker/Dockerfile.backend -t ap-police-backend .

# Verify GPU access
docker run --rm --gpus all nvidia/cuda:12.4.1-runtime-ubuntu22.04 nvidia-smi
```

### Run with GPU
```powershell
docker run --gpus all -p 8000:8000 \
  -e DATABASE_URL="postgresql+asyncpg://user:pass@host:5432/ap_police_llm" \
  -e LLM_PROVIDER=qwen_local \
  -e LLM_MODEL=Qwen/Qwen3-1.7B \
  -e LOCAL_MODEL_4BIT=true \
  -e JWT_SECRET_KEY="your-secret" \
  -e APP_ENV=production \
  -e DEBUG=false \
  -e HF_HOME=/app/hf_cache \
  -v hf_cache:/app/hf_cache \
  ap-police-backend
```

### Model caching
The model is downloaded once on first request and cached in `HF_HOME` (default `./hf_cache`). Mount a persistent volume to avoid re-downloading on every deployment:

```powershell
-v hf_cache:/app/hf_cache
```

### Health check after deployment
```bash
curl http://localhost:8000/health
```
Response includes `gpu.cuda_available`, `gpu.gpu_name`, `gpu.vram_gb`, `checks.model`, `checks.quantization`.

### Deployment smoke test
```powershell
# Quick (mock provider, no GPU needed)
python test_deployment.py

# Full (loads Qwen, tests generation)
python test_deployment.py --live

# With DB check
python test_deployment.py --live --db
```

### GPU memory sizing
| Model | Quantization | VRAM Required |
|-------|-------------|---------------|
| Qwen3-1.7B | 4-bit (nf4) | ~1.5 GB |
| Qwen3-1.7B | FP16 | ~3.5 GB |
| Qwen3-1.7B | FP32 | ~7 GB |

For a GTX 1650 4GB, use 4-bit quantization (`LOCAL_MODEL_4BIT=true`).

### Platform-specific instructions

**AWS ECS + GPU**
- Instance: `g4dn.xlarge` (T4 16GB)
- Task definition: `"resourceRequirements": [{"type": "GPU", "value": "1"}]`
- RDS PostgreSQL with pgvector extension

**GCP Cloud Run + GPU**
- Machine type: `nvidia-l4` or `nvidia-t4`
- Cloud SQL PostgreSQL with pgvector

**Azure Container Apps + GPU**
- Workload profile: `NC-T4` or `NC-A10`
- Azure Database for PostgreSQL with pgvector
