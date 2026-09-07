# API Design

## Overview

The AP Police LLM backend exposes a RESTful API for the frontend and future integrations. This document specifies the initial API design, including endpoints, request/response schemas, and authentication requirements.

## Base URL

```
Development: http://localhost:8000/api/v1
Production: https://api.ap-police-llm.gov.in/api/v1
```

## Authentication

All endpoints except `/health` and `/version` require a valid JWT token:

```
Authorization: Bearer <token>
```

## Response Format

All responses follow a consistent format:

```json
{
  "success": true,
  "data": {},
  "error": null,
  "metadata": {
    "request_id": "uuid",
    "timestamp": "ISO-8601"
  }
}
```

Error responses:

```json
{
  "success": false,
  "data": null,
  "error": {
    "code": "ERROR_CODE",
    "message": "Human readable message"
  },
  "metadata": {
    "request_id": "uuid",
    "timestamp": "ISO-8601"
  }
}
```

## Endpoints

### System

#### `GET /health`

Health check endpoint. No authentication required.

**Response**: `200 OK`

```json
{
  "success": true,
  "data": {
    "status": "healthy",
    "version": "0.1.0",
    "timestamp": "ISO-8601"
  }
}
```

#### `GET /version`

Version information. No authentication required.

**Response**: `200 OK`

```json
{
  "success": true,
  "data": {
    "version": "0.1.0",
    "build": "string",
    "model_version": "string"
  }
}
```

### Authentication

#### `POST /auth/login`

Authenticate user and receive JWT token.

**Request**:

```json
{
  "username": "string",
  "password": "string"
}
```

**Response**: `200 OK`

```json
{
  "success": true,
  "data": {
    "access_token": "string",
    "token_type": "bearer",
    "expires_in": 3600,
    "user": {
      "id": "uuid",
      "username": "string",
      "role": "constable|si|inspector|sp_dsp|admin"
    }
  }
}
```

#### `POST /auth/logout`

Invalidate current session. Requires authentication.

**Response**: `200 OK`

#### `GET /auth/me`

Get current user information. Requires authentication.

**Response**: `200 OK`

```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "username": "string",
    "role": "string",
    "permissions": ["string"]
  }
}
```

### Copilot

#### `POST /copilot/chat`

Send a message to the AI copilot. Requires authentication.

**Request**:

```json
{
  "message": "string",
  "conversation_id": "uuid (optional)",
  "context": {
    "document_id": "uuid (optional)",
    "task_type": "search|draft|summarize|translate"
  }
}
```

**Response**: `200 OK`

```json
{
  "success": true,
  "data": {
    "response": "string",
    "conversation_id": "uuid",
    "message_id": "uuid",
    "citations": [
      {
        "document_id": "uuid",
        "title": "string",
        "document_type": "string",
        "chunk_text": "string",
        "relevance_score": 0.95
      }
    ],
    "metadata": {
      "model_version": "string",
      "retrieval_time_ms": 0,
      "generation_time_ms": 0
    }
  }
}
```

#### `GET /copilot/conversations`

List user's conversations. Requires authentication.

**Query Parameters**:
- `page` (int, default: 1)
- `limit` (int, default: 20)

**Response**: `200 OK`

```json
{
  "success": true,
  "data": {
    "conversations": [
      {
        "id": "uuid",
        "title": "string",
        "created_at": "ISO-8601",
        "updated_at": "ISO-8601",
        "message_count": 0
      }
    ],
    "total": 0,
    "page": 1,
    "limit": 20
  }
}
```

### Knowledge

#### `POST /knowledge/search`

Search the knowledge base. Requires authentication.

**Request**:

```json
{
  "query": "string",
  "filters": {
    "document_type": "sop|circular|law|manual",
    "jurisdiction": "string",
    "language": "en|te|bilingual",
    "date_from": "ISO-8601",
    "date_to": "ISO-8601"
  },
  "top_k": 5
}
```

**Response**: `200 OK`

```json
{
  "success": true,
  "data": {
    "results": [
      {
        "document_id": "uuid",
        "chunk_id": "uuid",
        "title": "string",
        "document_type": "string",
        "chunk_text": "string",
        "relevance_score": 0.95,
        "metadata": {}
      }
    ],
    "total_results": 0,
    "query_time_ms": 0
  }
}
```

#### `GET /knowledge/documents`

List available documents. Requires authentication.

**Query Parameters**:
- `page` (int, default: 1)
- `limit` (int, default: 20)
- `document_type` (string, optional)
- `classification` (string, optional)

**Response**: `200 OK`

```json
{
  "success": true,
  "data": {
    "documents": [
      {
        "id": "uuid",
        "title": "string",
        "document_type": "string",
        "classification": "string",
        "language": "string",
        "jurisdiction": "string",
        "issue_date": "ISO-8601",
        "chunk_count": 0
      }
    ],
    "total": 0,
    "page": 1,
    "limit": 20
  }
}
```

### FIR Assistant

#### `POST /fir/draft`

Generate FIR draft. Requires authentication.

**Request**:

```json
{
  "complaint_text": "string",
  "language": "en|te",
  "template_type": "standard|special"
}
```

**Response**: `200 OK`

```json
{
  "success": true,
  "data": {
    "draft_id": "uuid",
    "draft_text": "string",
    "language": "string",
    "sections_referenced": ["string"],
    "citations": [],
    "warnings": ["string"]
  }
}
```

#### `POST /fir/validate`

Validate FIR draft. Requires authentication.

**Request**:

```json
{
  "draft_text": "string",
  "draft_id": "uuid (optional)"
}
```

**Response**: `200 OK`

```json
{
  "success": true,
  "data": {
    "is_valid": true,
    "issues": [
      {
        "type": "missing_field|invalid_format|legal_issue",
        "field": "string",
        "message": "string",
        "severity": "error|warning"
      }
    ]
  }
}
```

### Reports

#### `POST /reports/summarize`

Summarize a document or text. Requires authentication.

**Request**:

```json
{
  "text": "string",
  "document_id": "uuid (optional)",
  "summary_type": "brief|detailed|executive",
  "language": "en|te"
}
```

**Response**: `200 OK`

```json
{
  "success": true,
  "data": {
    "summary_id": "uuid",
    "summary_text": "string",
    "language": "string",
    "key_points": ["string"],
    "source_document_id": "uuid"
  }
}
```

#### `POST /reports/draft`

Generate report draft. Requires authentication.

**Request**:

```json
{
  "report_type": "investigation|incident|progress",
  "parameters": {},
  "language": "en|te"
}
```

**Response**: `200 OK`

```json
{
  "success": true,
  "data": {
    "draft_id": "uuid",
    "draft_text": "string",
    "report_type": "string",
    "language": "string",
    "template_used": "string"
  }
}
```

### Translation

#### `POST /translate`

Translate text between Telugu and English. Requires authentication.

**Request**:

```json
{
  "text": "string",
  "source_language": "en|te",
  "target_language": "en|te"
}
```

**Response**: `200 OK`

```json
{
  "success": true,
  "data": {
    "translated_text": "string",
    "source_language": "string",
    "target_language": "string",
    "confidence": 0.95
  }
}
```

### Admin (SP/DSP and Admin only)

#### `GET /admin/users`

List all users. Requires admin authentication.

**Response**: `200 OK`

```json
{
  "success": true,
  "data": {
    "users": [
      {
        "id": "uuid",
        "username": "string",
        "role": "string",
        "is_active": true,
        "last_login": "ISO-8601"
      }
    ],
    "total": 0
  }
}
```

#### `GET /admin/audit`

Review audit logs. Requires admin authentication.

**Query Parameters**:
- `start_date` (ISO-8601)
- `end_date` (ISO-8601)
- `user_id` (uuid, optional)
- `event_type` (string, optional)
- `page` (int, default: 1)
- `limit` (int, default: 50)

**Response**: `200 OK`

```json
{
  "success": true,
  "data": {
    "logs": [
      {
        "id": "uuid",
        "timestamp": "ISO-8601",
        "event_type": "string",
        "user_id": "uuid",
        "action": "string",
        "resource": "string",
        "result": "success|failure"
      }
    ],
    "total": 0,
    "page": 1,
    "limit": 50
  }
}
```

## Error Codes

| Code | Description |
|------|-------------|
| `AUTH_001` | Invalid credentials |
| `AUTH_002` | Token expired |
| `AUTH_003` | Insufficient permissions |
| `AUTH_004` | Account disabled |
| `VAL_001` | Invalid request format |
| `VAL_002` | Missing required field |
| `VAL_003` | Invalid field value |
| `SYS_001` | Internal server error |
| `SYS_002` | Service unavailable |
| `SYS_003` | Rate limit exceeded |
| `RAG_001` | No relevant documents found |
| `RAG_002` | Document access denied |
| `LLM_001` | Model inference error |
| `LLM_002` | Model unavailable |

## Rate Limiting

| Endpoint Category | Limit |
|------------------|-------|
| Authentication | 10 requests/minute |
| Copilot chat | 30 requests/minute |
| Knowledge search | 60 requests/minute |
| FIR drafting | 10 requests/minute |
| Admin operations | 100 requests/minute |

## Versioning

API version is included in the URL path: `/api/v1/`

Breaking changes require a new version number. Non-breaking changes (new endpoints, optional fields) are added to the current version.
