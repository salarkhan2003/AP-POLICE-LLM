# Architecture

## System Overview

The AP Police LLM system is designed as a secure, modular AI copilot for authorized law enforcement personnel. The architecture separates concerns across clearly defined layers, ensuring security, auditability, and maintainability.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────┐
│                      OFFICER / USER                     │
└─────────────────────────┬───────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│                   AUTHENTICATION                        │
│              (JWT / Session Management)                 │
└─────────────────────────┬───────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│              AUTHORIZATION / RBAC                        │
│         (Role-based Access Control Layer)               │
└─────────────────────────┬───────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│                     AI GATEWAY                           │
│           (Rate Limiting, Input Validation)             │
└─────────────────────────┬───────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│                    ORCHESTRATOR                          │
│                                                         │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐  │
│  │   RAG    │ │   LLM    │ │  TOOLS   │ │ DOCUMENT │  │
│  │ Pipeline │ │ Service  │ │ /Agents  │ │ Processing│  │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘  │
│                                                         │
│  ┌──────────────────────────────────────────────────┐  │
│  │              AUDIT LOGGING                        │  │
│  │        (All operations are logged)                │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

## RAG Pipeline Architecture

```
┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐
│Documents │───▶│ Parsing  │───▶│Chunking  │───▶│Embeddings│
└──────────┘    └──────────┘    └──────────┘    └──────────┘
                                                       │
                                                       ▼
┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐
│  Cited   │◀───│   LLM    │◀───│ Reranker │◀───│ VectorDB │
│ Response │    │Service   │    │          │    │ (pgvector)│
└──────────┘    └──────────┘    └──────────┘    └──────────┘
                                               ▲
                                               │
                                      ┌────────────────┐
                                      │ Auth-filtered  │
                                      │  Retrieval     │
                                      └────────────────┘
```

## Component Responsibilities

### Authentication Service
- Validates officer credentials
- Issues and manages JWT tokens
- Enforces session policies
- Integrates with departmental identity systems (future)

### Authorization / RBAC
- Enforces role-based access at the API and data layer
- Filters RAG retrieval by classification level
- Controls feature access by role
- **Must be enforced server-side, not only in the frontend**

### AI Gateway
- Rate limiting per user and role
- Input validation and sanitization
- Prompt injection detection (future)
- Request routing

### Orchestrator
- Coordinates between RAG, LLM, tools, and document processing
- Manages conversation context
- Enforces safety policies
- Logs all interactions

### RAG Pipeline
- **Ingestion**: Parses documents, chunks text, generates embeddings
- **Retrieval**: Authorization-filtered vector search with optional reranking
- **Generation**: Constructs prompts with retrieved context, generates cited responses

### LLM Service
- Abstracts model provider interface
- Supports local and API-based models
- Manages model loading, inference, and resource allocation
- Configurable model selection

### Audit Service
- Logs all user actions, queries, and system responses
- Stores audit trails in append-only storage
- Supports compliance review and oversight
- Never logs sensitive content (PII, classified details)

### Document Service
- Manages document ingestion and storage
- Handles metadata extraction and indexing
- Supports multiple document formats
- Enforces document-level access control

## Data Flow

1. Officer submits query through frontend
2. Authentication validates JWT token
3. Authorization checks role permissions
4. AI Gateway validates and rate-limits request
5. Orchestrator receives the request
6. RAG pipeline retrieves relevant authorized documents
7. LLM generates response using retrieved context
8. Response includes source citations
9. Audit service logs the entire interaction
10. Response returned to officer

## Security Boundaries

- **Frontend ↔ Backend**: HTTPS, JWT authentication
- **Backend ↔ Database**: Encrypted connection, service account
- **Backend ↔ LLM**: Local inference or secured API
- **All layers**: Input validation, output sanitization

## Design Principles

1. **Security by Design**: Authentication and authorization at every layer
2. **Modularity**: Components are loosely coupled and independently testable
3. **Configurability**: Model selection, RAG parameters, and features are configurable
4. **Auditability**: All operations are logged for compliance
5. **Extensibility**: New tools, models, and features can be added without core changes
6. **Separation of Concerns**: Training, inference, and evaluation are independent

## Future Considerations

- GPU inference server for production model serving
- Multi-region deployment for redundancy
- Voice interaction pipeline
- Specialized police AI agents
- Real-time collaboration features
- Integration with departmental systems
