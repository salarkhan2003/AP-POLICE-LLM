# Anonymized Data

## Purpose

This directory contains real data that has been de-identified to remove personal identifiable information (PII) and sensitive details. Anonymized data must be created with explicit authorization and proper de-identification procedures.

## Allowed Data

- Anonymized FIR content (with approval)
- De-identified complaint summaries
- Anonymized investigation reports (with approval)
- De-identified training materials
- Anonymized legal references with real context

## Prohibited Data

- Data without explicit authorization for anonymization
- Partially anonymized data (all PII must be removed)
- Data where anonymization cannot be verified
- Data that could be re-identified
- Any data exceeding the scope of authorization

## Anonymization Requirements

Before placing data in this directory:

1. Obtain explicit authorization for anonymization
2. Perform comprehensive PII detection
3. Apply appropriate de-identification techniques
4. Verify anonymization effectiveness
5. Document all anonymization steps
6. Store authorization and verification records

## PII Detection

The following must be detected and removed:

### Direct Identifiers

- Names (personal names, aliases)
- Phone numbers
- Email addresses
- Physical addresses
- ID numbers (Aadhaar, PAN, etc.)
- Vehicle registration numbers
- GPS coordinates
- IP addresses

### Indirect Identifiers

- Dates of birth
- Specific dates (may need generalization)
- Unique physical descriptions
- Specific locations (may need generalization)
- Family relationships
- Employment details

### Sensitive Information

- Medical information
- Financial information
- Religious affiliation
- Political opinions
- Criminal history (beyond scope)
- Witness information
- Informant identities

## De-identification Techniques

| Technique | Use Case | Example |
|-----------|----------|---------|
| Masking | Direct identifiers | "John Doe" → "[NAME]" |
| Generalization | Indirect identifiers | "25 years old" → "25-30 years" |
| Suppression | High-risk identifiers | Remove entirely |
| Perturbation | Numerical data | Add noise to values |
| Synonym replacement | Text content | Replace with similar terms |

## Expected Formats

```
anonymized/
├── dataset_name/
│   ├── data.jsonl          # JSON Lines format
│   ├── metadata.json       # Dataset metadata
│   ├── anonymization_log.json  # Anonymization details
│   ├── verification_report.json  # Verification results
│   └── README.md           # Dataset description
```

### Metadata Format

```json
{
  "dataset_name": "string",
  "version": "string",
  "created_at": "ISO-8601",
  "source": "anonymized",
  "classification": "anonymized",
  "total_samples": 0,
  "description": "string",
  "original_classification": "string",
  "anonymization_date": "ISO-8601",
  "anonymization_method": "string",
  "verification_status": "verified|pending|failed"
}
```

### Anonymization Log

```json
{
  "anonymization_id": "string",
  "anonymized_by": "string",
  "anonymization_date": "ISO-8601",
  "techniques_applied": [
    {
      "type": "masking|generalization|suppression",
      "field": "string",
      "original_type": "string",
      "count": 0
    }
  ],
  "total_pii_removed": 0,
  "verification_performed": true,
  "verification_date": "ISO-8601"
}
```

### Verification Report

```json
{
  "verification_id": "string",
  "verified_by": "string",
  "verification_date": "ISO-8601",
  "method": "automated|manual|hybrid",
  "pii_detected_post_anonymization": 0,
  "status": "passed|failed",
  "notes": "string"
}
```

## Verification Requirements

Anonymized data must be verified:

1. **Automated scanning**: Use PII detection tools
2. **Manual review**: Expert review of samples
3. **Re-identification risk assessment**: Evaluate risk level
4. **Documentation**: Record all verification steps

## Access Control

| Action | Required Role |
|--------|--------------|
| Read | Authorized project members |
| Write | Data stewards with authorization |
| Delete | Admins only |
| Verify | Security reviewers |

## Audit Requirements

All operations on anonymized data must be logged:

- Creation and anonymization details
- Verification results
- Access logs
- Any modifications

## Re-identification Risk

Even with anonymization, some risk remains:

1. **Linkage attacks**: Combining with other datasets
2. **Inference attacks**: Deducing information from context
3. **Uniqueness**: Rare combinations may be identifiable

### Mitigation

- Limit dataset size
- Generalize more aggressively
- Restrict access
- Monitor for misuse
- Regular risk assessment

## Notes

- Anonymized data is higher risk than synthetic data
- Requires explicit authorization and verification
- Must be regularly re-verified for PII leakage
- Store verification records securely
- Consider synthetic data as a safer alternative
