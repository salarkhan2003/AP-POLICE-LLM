# Data Directory

## Overview

This directory contains data used for training, evaluation, and RAG for the AP Police LLM project. Data is organized by classification level and type.

## Data Lifecycle

```
Raw Data
  ↓
Validation
  ↓
Classification
  ↓
Sensitive Data Detection
  ↓
De-identification
  ↓
Cleaning
  ↓
Structuring
  ↓
Dataset Versioning
  ↓
Training / RAG / Evaluation
```

## Directory Structure

```
data/
├── README.md              # This file
├── public/                # Public domain documents
├── approved_internal/     # Internal departmental documents (authorized)
├── synthetic/             # AI-generated training data
└── anonymized/            # De-identified real data
```

## Classification Levels

| Directory | Classification | Description |
|-----------|---------------|-------------|
| `public/` | Public | Freely available information |
| `approved_internal/` | Internal | Authorized departmental documents |
| `synthetic/` | N/A | AI-generated data |
| `anonymized/` | De-identified | Real data with PII removed |

## Data Governance

See `docs/data-governance.md` for complete data handling policies.

### Key Rules

1. **Never commit real police data** without explicit authorization
2. **Never commit PII** of any individual
3. **Never commit credentials** or secrets
4. **Always classify data** before ingestion
5. **Track provenance** for all datasets
6. **Version control** all datasets

## Allowed Data Sources

- Public legal documents and statutes
- Published government circulars (public versions)
- Synthetic data generated for training
- Anonymized data with explicit approval
- Open-source datasets for language model training

## Prohibited Data

- Real criminal records
- Personal identifiable information (PII)
- Real FIR content (without anonymization approval)
- Witness statements
- Informant identities
- Active operational details
- Classified investigation information
- Any data without proper authorization

## Dataset Format

All datasets should include:

```json
{
  "metadata": {
    "dataset_name": "string",
    "version": "string",
    "created_at": "ISO-8601",
    "source": "string",
    "classification": "string",
    "total_samples": 0,
    "description": "string"
  },
  "data": [
    {
      "id": "string",
      "input": "string",
      "output": "string",
      "metadata": {}
    }
  ]
}
```

## Adding Data

1. Classify the data according to governance policy
2. Place in the appropriate directory
3. Create a metadata file describing the dataset
4. Run validation checks
5. Document the data source and processing steps
6. Commit with a descriptive message

## Version Control

Datasets should be versioned:

```
data/public/
├── dataset_name/
│   ├── v1.0/
│   │   ├── data.jsonl
│   │   ├── metadata.json
│   │   └── README.md
│   └── v1.1/
│       ├── data.jsonl
│       ├── metadata.json
│       └── README.md
```

## Storage Guidelines

- Keep datasets as small as possible for development
- Use efficient formats (JSONL, Parquet)
- Compress large files
- Document storage requirements
- Track dataset sizes in metadata
