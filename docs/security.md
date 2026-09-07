# Security: Crime/Case Document Handling

## CRITICAL WARNING

**Real confidential police case records, FIRs, investigation reports, and
sensitive operational documents MUST NOT be uploaded to external APIs
(Groq, OpenAI, Google, etc.) without explicit organizational approval.**

## What This Demo Uses

This demo uses ONLY:
- Approved public/sample documents in `data/public/`
- Synthetic test documents (created for testing, not real case data)
- Documents explicitly approved for demo purposes in `CRIME AND POLICE DOCUMENTS/`

## Data Flow (What Goes Where)

```
User Question
    ↓
FAISS Local Search (no data leaves your machine)
    ↓
Retrieved Chunks (minimized context, not full documents)
    ↓
Groq API (only the prompt with retrieved context)
    ↓
Answer + Citations
```

**Only the retrieved context chunks and the user question are sent to Groq.
Full documents are never transmitted externally.**

## Before Production Deployment

1. **Get explicit approval** from State DGP / appropriate authority
2. **Classify all documents** — only approved categories may be processed
3. **Review what data** flows to Groq (via prompt_builder output)
4. **Implement access controls** — role-based access to copilot
5. **Enable audit logging** — track all queries and responses
6. **Consider on-premises deployment** — run LLM locally for sensitive data
7. **Data residency** — ensure compliance with Indian data protection laws

## Source Categories

| Category | Description | External API? |
|----------|-------------|---------------|
| `public` | Public/sample documents | Yes (demo only) |
| `crime_case_demo` | Approved crime/case test docs | Yes (demo only) |
| `sop` | Standard Operating Procedures | Check classification |
| `legal` | Legal references | Check classification |
| `training` | Training materials | Check classification |

## Environment Variables

```env
# Source categories enabled in this deployment
SOURCE_CATEGORIES=public,crime_case_demo,sop,legal,training
```

## Audit Trail

All queries and responses are logged when `AUDIT_LOG_ENABLED=true`.
Logs are stored in `AUDIT_LOG_DIR` (default: `./logs/audit`).

**Never log full document content.** The ingestion scripts log only:
- Document titles and file paths
- Chunk counts
- No document text content
