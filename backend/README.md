# Backend Module

## Overview

The backend provides the API layer for the AP Police LLM system. It handles authentication, authorization, request routing, and orchestration of AI services.

## Structure

```
backend/
├── README.md
├── __init__.py
├── app/
│   ├── __init__.py
│   ├── main.py             # FastAPI application
│   ├── api/
│   │   ├── __init__.py
│   │   ├── health.py       # Health check endpoints
│   │   ├── copilot.py      # Copilot chat endpoints
│   │   ├── knowledge.py    # Knowledge search endpoints
│   │   ├── fir.py          # FIR assistant endpoints
│   │   ├── reports.py      # Report generation endpoints
│   │   └── admin.py        # Admin endpoints
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py       # Application configuration
│   │   └── database.py     # Database connection
│   ├── auth/
│   │   ├── __init__.py
│   │   ├── dependencies.py # Auth dependencies
│   │   └── jwt.py          # JWT utilities
│   ├── models/
│   │   ├── __init__.py
│   │   └── database.py     # SQLAlchemy models
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── requests.py     # Request/response schemas
│   ├── services/
│   │   ├── __init__.py
│   │   ├── llm_service.py  # LLM service abstraction
│   │   ├── rag_service.py  # RAG service
│   │   ├── document_service.py  # Document service
│   │   ├── audit_service.py     # Audit service
│   │   └── auth_service.py      # Authorization service
│   ├── llm/
│   │   ├── __init__.py
│   │   └── provider.py     # LLM provider interface
│   ├── rag/
│   │   ├── __init__.py
│   │   └── pipeline.py     # RAG pipeline
│   ├── audit/
│   │   ├── __init__.py
│   │   └── logger.py       # Audit logging
│   └── security/
│       ├── __init__.py
│       └── middleware.py    # Security middleware
└── tests/
    ├── __init__.py
    ├── test_health.py
    └── test_api.py
```

## Quick Start

```bash
# Install dependencies
pip install -e ".[dev]"

# Set up environment
cp .env.example .env

# Run server
make backend
# Or:
cd backend && python -m uvicorn app.main:app --reload
```

## API Endpoints

### System

- `GET /health` - Health check
- `GET /version` - Version information

### Authentication

- `POST /api/v1/auth/login` - Login
- `POST /api/v1/auth/logout` - Logout
- `GET /api/v1/auth/me` - Current user

### Copilot

- `POST /api/v1/copilot/chat` - Chat with AI copilot
- `GET /api/v1/copilot/conversations` - List conversations

### Knowledge

- `POST /api/v1/knowledge/search` - Search knowledge base
- `GET /api/v1/knowledge/documents` - List documents

### FIR Assistant

- `POST /api/v1/fir/draft` - Generate FIR draft
- `POST /api/v1/fir/validate` - Validate FIR draft

### Reports

- `POST /api/v1/reports/summarize` - Summarize document
- `POST /api/v1/reports/draft` - Generate report

### Translation

- `POST /api/v1/translate` - Translate text

### Admin

- `GET /api/v1/admin/users` - List users
- `GET /api/v1/admin/audit` - Review audit logs

## Configuration

See `docs/api-design.md` for complete API documentation.

## TODO

- [ ] Implement JWT authentication
- [ ] Add RBAC authorization
- [ ] Create audit logging
- [ ] Implement rate limiting
- [ ] Add input validation
- [ ] Create health monitoring
- [ ] Add API documentation (OpenAPI)
