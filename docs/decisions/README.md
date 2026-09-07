# Architecture Decision Records

This directory contains Architecture Decision Records (ADRs) for the AP Police LLM project.

## What is an ADR?

An ADR captures a significant architectural decision along with its context and consequences. Each ADR is a lightweight document that records:

- **Title** - Short name for the decision
- **Status** - Proposed, Accepted, Deprecated, or Superseded
- **Context** - The situation and constraints
- **Decision** - What was decided
- **Consequences** - The outcomes (positive and negative)

## ADR Format

```markdown
# ADR-NNN: Title

Status: Proposed | Accepted | Deprecated | Superseded by ADR-XXX

## Context

[Description of the situation and constraints]

## Decision

[What was decided and why]

## Consequences

### Positive
- [Benefit 1]
- [Benefit 2]

### Negative
- [Trade-off 1]
- [Trade-off 2]

### Risks
- [Risk 1]
```

## Current ADRs

| ADR | Title | Status |
|-----|-------|--------|
| ADR-001 | Use PostgreSQL with pgvector for RAG storage | Accepted |
| ADR-002 | FastAPI as backend framework | Accepted |
| ADR-003 | Next.js for frontend application | Accepted |
| ADR-004 | Environment-based configuration | Accepted |

## Creating New ADRs

1. Copy the template above
2. Name the file `ADR-NNN-short-title.md`
3. Increment the number sequentially
4. Add a row to the table above
5. Submit as part of a pull request

## When to Create an ADR

Create an ADR when:

- Choosing between significant architectural alternatives
- Establishing patterns that will persist
- Making decisions with security or data governance implications
- Selecting core technology stack components
- Defining API contracts or data models
