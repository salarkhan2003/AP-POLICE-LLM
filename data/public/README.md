# Public Data

## Purpose

This directory contains publicly available documents that can be freely used for training, RAG, and evaluation without restrictions.

## Allowed Data

- Published legal statutes and acts
- Government circulars (public versions)
- Public notices and announcements
- Open-source training datasets
- Published police manuals (public versions)
- Training materials (public versions)

## Prohibited Data

- Internal departmental documents
- Any data marked as sensitive or confidential
- Personal identifiable information (PII)
- Real criminal records
- Operational details
- Any data requiring authorization

## Expected Formats

```
public/
├── dataset_name/
│   ├── data.jsonl          # JSON Lines format
│   ├── metadata.json       # Dataset metadata
│   └── README.md           # Dataset description
```

### JSONL Format

Each line is a JSON object:

```json
{"id": "pub_001", "input": "query", "output": "response", "source": "legal_act_name"}
```

### Metadata Format

```json
{
  "dataset_name": "string",
  "version": "string",
  "created_at": "ISO-8601",
  "source": "string",
  "classification": "public",
  "total_samples": 0,
  "description": "string",
  "license": "string"
}
```

## Provenance Requirements

Every dataset must document:

1. Original source of the data
2. Date of collection
3. Processing steps applied
4. Version number
5. Responsible person

## Example Datasets (Future)

- Indian Penal Code sections
- Code of Criminal Procedure
- Andhra Pradesh state laws
- Published police circulars
- Public training materials

## Notes

- This directory is the lowest risk for development
- Can be used freely for testing and development
- Still requires proper metadata and versioning
- Verify public status before adding data
