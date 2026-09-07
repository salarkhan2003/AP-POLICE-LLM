# Security

## Overview

Security is a first-class concern for the AP Police LLM system. As a law enforcement AI tool, it must protect sensitive data, prevent unauthorized access, and maintain complete accountability through audit logging.

## Threat Model

### Primary Threats

| Threat | Impact | Mitigation |
|--------|--------|------------|
| Unauthorized access | High | Authentication + RBAC |
| Data exfiltration | High | Server-side authorization, output filtering |
| Prompt injection | High | Input validation, sanitization |
| Model abuse | Medium | Rate limiting, output monitoring |
| Sensitive data leakage | High | Classification enforcement, audit logging |
| Insider threats | High | Least privilege, audit trails |
| Supply chain attacks | Medium | Dependency scanning, version pinning |

## Authentication

### Current Design

- JWT-based authentication
- Token expiration and renewal
- Secure token storage (httpOnly cookies or secure headers)

### Future Design

- Integration with departmental identity provider
- Multi-factor authentication
- Session management with device tracking

### Implementation Notes

- Authentication is handled at the API gateway level
- All endpoints except `/health` and `/version` require authentication
- Tokens must be validated on every request
- Failed authentication attempts are logged

## Authorization / RBAC

### Role Hierarchy

```
System Admin
  └── SP / DSP (Full access)
        └── Inspector (Standard+)
              └── Sub-Inspector (Standard)
                    └── Constable (Basic)
```

### Permission Matrix

| Feature | Constable | SI | Inspector | SP/DSP | Admin |
|---------|-----------|-----|-----------|--------|-------|
| Knowledge search | ✓ | ✓ | ✓ | ✓ | ✓ |
| SOP/circular search | ✓ | ✓ | ✓ | ✓ | ✓ |
| Legal references | ✓ | ✓ | ✓ | ✓ | ✓ |
| FIR drafting | ✓ | ✓ | ✓ | ✓ | ✓ |
| Report drafting | ✗ | ✓ | ✓ | ✓ | ✓ |
| Investigation support | ✗ | ✗ | ✓ | ✓ | ✓ |
| Admin features | ✗ | ✗ | ✗ | ✗ | ✓ |
| Audit review | ✗ | ✗ | ✗ | ✓ | ✓ |
| User management | ✗ | ✗ | ✗ | ✗ | ✓ |

### Critical Security Rule

**Access restrictions MUST be enforced server-side and at the data/retrieval layer, NOT only in the frontend.**

Frontend role checks are for UX only. Actual security enforcement happens:
1. At the API gateway (authentication)
2. At the service layer (authorization)
3. At the data layer (data filtering)
4. At the RAG layer (retrieval filtering)

## Data Classification Enforcement

| Classification | Enforcement |
|---------------|-------------|
| Public | No restrictions |
| Internal | Requires authenticated user |
| Sensitive | Requires specific role + audit log |
| Confidential | Requires named individual + approval + audit |

## Encryption

### At Rest

- Database encryption (PostgreSQL TDE or disk-level)
- Model weights encrypted storage
- Backup encryption

### In Transit

- HTTPS/TLS for all communications
- Encrypted database connections
- Encrypted inter-service communication

### Secrets Management

- Environment variables for configuration
- No secrets in code or configuration files
- Secret rotation procedures
- Audit access to secrets

## Audit Logging

### What is Logged

| Event | Details |
|-------|---------|
| Authentication | Login attempts, token issuance, logout |
| Authorization | Access grants, denials |
| Queries | User queries (sanitized) |
| RAG retrieval | Documents accessed, authorization checks |
| LLM interactions | Prompt summary, response summary |
| Document access | Which documents were retrieved |
| Errors | System errors (without sensitive data) |
| Admin actions | Configuration changes, user management |

### What is NOT Logged

- Full prompt content (may contain sensitive info)
- Full LLM response (may contain sensitive info)
- Passwords or credentials
- PII of officers or civilians

### Audit Log Schema

```json
{
  "timestamp": "ISO-8601",
  "event_type": "string",
  "user_id": "string",
  "role": "string",
  "action": "string",
  "resource": "string",
  "result": "success|failure",
  "ip_address": "string",
  "details": "object"
}
```

## Prompt Injection Protection

### Input Validation

- Sanitize user inputs before processing
- Remove control characters and special tokens
- Validate input length limits
- Check for known injection patterns

### Output Validation

- Filter sensitive information from responses
- Validate response format
- Check for data leakage patterns
- Human review for high-risk outputs

### Future Enhancements

- Dedicated prompt injection detection model
- Output content classification
- Real-time monitoring for abuse patterns

## Data Exfiltration Prevention

- Server-side authorization filtering
- Response content scanning
- Rate limiting per user/role
- Network egress controls
- Audit logging of all data access

## Sensitive Output Handling

When the system generates responses:

1. Check for PII in outputs
2. Verify classification-appropriate content
3. Log response metadata (not full content)
4. Support human review for high-risk queries
5. Flag uncertain or sensitive responses

## Human Oversight

- High-risk queries flagged for review
- Sensitive document access logged and reviewable
- Model outputs can be overridden by authorized users
- Feedback mechanism for incorrect responses
- Regular audit review process

## Security Checklist

- [ ] Authentication on all endpoints
- [ ] Authorization enforced server-side
- [ ] Data classification respected at retrieval
- [ ] Audit logging for all operations
- [ ] No secrets in code
- [ ] Input validation on all endpoints
- [ ] Output filtering for sensitive data
- [ ] Rate limiting enabled
- [ ] HTTPS enforced
- [ ] Database connections encrypted
- [ ] Dependencies regularly updated
- [ ] Security documentation maintained
