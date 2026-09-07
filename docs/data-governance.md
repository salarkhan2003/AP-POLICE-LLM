# Data Governance

## Overview

This document establishes the data governance framework for the AP Police LLM project. It defines how data is collected, classified, processed, stored, and retired throughout its lifecycle.

## Data Classification Levels

| Level | Description | Examples | Handling |
|-------|-------------|----------|----------|
| **Public** | Freely available information | Published laws, public circulars | Standard storage, no restrictions |
| **Internal** | For authorized personnel only | Departmental SOPs, training materials | Encrypted storage, access logging |
| **Sensitive** | Restricted access required | Personnel data, operational details | Strong encryption, RBAC, audit |
| **Confidential** | Strictly controlled | Case details, witness information | Maximum protection, need-to-know |
| **Prohibited** | Never to be ingested | Real criminal records, personal data of suspects | Must not enter the system |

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

### Stage Descriptions

1. **Raw Data**: Original document as received
2. **Validation**: Format check, integrity verification, authenticity confirmation
3. **Classification**: Assign data classification level
4. **Sensitive Data Detection**: Scan for PII, credentials, classified information
5. **De-identification**: Remove or mask sensitive elements
6. **Cleaning**: Normalize text, fix formatting, remove noise
7. **Structuring**: Convert to usable format (JSON, chunks, etc.)
8. **Dataset Versioning**: Version control with metadata
9. **Training / RAG / Evaluation**: Use in appropriate pipeline

## Data Directory Structure

```
data/
├── public/              # Public domain documents
├── approved_internal/   # Internal departmental documents (authorized)
├── synthetic/           # AI-generated training data
├── anonymized/          # De-identified real data
└── README.md            # This governance document
```

## Allowed Data Sources

### For Development and Testing

- Public legal documents and statutes
- Published government circulars (public versions)
- Synthetic data generated for training
- Anonymized data with explicit approval
- Open-source datasets for language model training

### For Production (Future, with approval)

- Department-approved internal documents
- Anonymized operational data (with explicit authorization)
- Synthetic data calibrated to real patterns

## Prohibited Data

The following must **never** enter this repository or system:

- Real criminal records
- Personal identifiable information (PII) of suspects or victims
- Real FIR content (without anonymization approval)
- Witness statements
- Informant identities
- Active operational details
- Classified investigation information
- Any data without proper authorization
- Credentials, API keys, or secrets
- Real personal data of any individual

## Synthetic Data Guidelines

When generating synthetic data:

1. **Never** base synthetic records on real cases
2. Ensure synthetic data is clearly labeled as synthetic
3. Use fictional names, addresses, and identifiers
4. Validate that synthetic data doesn't inadvertently reference real entities
5. Document the generation process and parameters
6. Version synthetic datasets with provenance metadata

## Data Provenance Requirements

Every dataset must track:

| Field | Description |
|-------|-------------|
| `source` | Origin of the data |
| `classification` | Data sensitivity level |
| `authorization` | Who approved ingestion |
| `date_collected` | When the data was collected |
| `date_processed` | When it was processed |
| `processing_steps` | What transformations were applied |
| `version` | Dataset version number |
| `retention_policy` | How long data is retained |
| `responsible_person` | Who is accountable |

## Access Control

| Classification | Read Access | Write Access | Delete Access |
|---------------|-------------|--------------|---------------|
| Public | All users | Data stewards | Admins |
| Internal | Authorized roles | Data stewards | Admins |
| Sensitive | Specific roles only | Admins | Admins |
| Confidential | Named individuals | System only | System only |

## Data Retention

| Data Type | Retention Period | Disposal Method |
|-----------|-----------------|-----------------|
| Raw ingested data | Until processed + 30 days | Secure deletion |
| Processed datasets | Duration of project | Secure deletion |
| Synthetic data | Duration of project | Standard deletion |
| Audit logs | 7 years | Archive then delete |
| Model artifacts | Duration of project | Secure deletion |

## Compliance Requirements

- Indian IT Act, 2000 and amendments
- AP Police departmental regulations
- Right to Information Act provisions
- Data Protection Bill (when enacted)
- Internal security policies

## Incident Response

If sensitive data is accidentally committed:

1. Immediately notify the project lead
2. Do not push to remote repositories
3. Remove from git history using `git filter-branch` or BFG
4. Rotate any exposed credentials
5. Document the incident
6. Review and improve controls

## Review and Audit

- Data governance is reviewed quarterly
- Access logs are reviewed monthly
- Data classification is validated at ingestion
- Prohibited data scans run on every ingestion
