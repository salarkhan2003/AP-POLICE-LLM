# Approved Internal Data

## Purpose

This directory contains internal departmental documents that have been explicitly approved for use in the AP Police LLM project. Access to this data requires authorization.

## Allowed Data

- Department-approved SOPs
- Internal circulars (with approval)
- Training materials (internal versions)
- Procedural documents
- Reference materials
- Departmental guidelines

## Prohibited Data

- Data without explicit written authorization
- Personal identifiable information (PII)
- Real criminal records
- Active operational details
- Classified investigation information
- Witness or informant data
- Any data beyond the scope of authorization

## Authorization Requirements

Before placing data in this directory:

1. Obtain written authorization from the data owner
2. Complete data classification assessment
3. Perform PII scan and anonymization if needed
4. Document provenance and processing steps
5. Create metadata file with authorization details
6. Store authorization documents separately (not in repo)

## Expected Formats

```
approved_internal/
├── dataset_name/
│   ├── data.jsonl          # JSON Lines format
│   ├── metadata.json       # Dataset metadata
│   ├── authorization.json  # Authorization details
│   └── README.md           # Dataset description
```

### Authorization Metadata

```json
{
  "authorization_id": "string",
  "authorized_by": "string",
  "authorization_date": "ISO-8601",
  "scope": "string",
  "expiry_date": "ISO-8601",
  "conditions": ["string"]
}
```

### Dataset Metadata

```json
{
  "dataset_name": "string",
  "version": "string",
  "created_at": "ISO-8601",
  "source": "string",
  "classification": "internal",
  "total_samples": 0,
  "description": "string",
  "authorization_id": "string"
}
```

## Access Control

| Action | Required Role |
|--------|--------------|
| Read | Authorized project members |
| Write | Data stewards with approval |
| Delete | Admins only |

## Audit Requirements

All access to this data must be logged:

- Who accessed the data
- When it was accessed
- What operations were performed
- Purpose of access

## Data Handling

1. Data must be encrypted at rest
2. Access must be logged
3. Sharing outside the project is prohibited
4. Data must be returned/destroyed when authorization expires
5. Regular audits of access logs

## Notes

- This directory requires careful handling
- Never commit authorization documents to the repository
- Store authorization details in a secure, separate system
- Review authorization status quarterly
- Remove data when authorization expires
