# Synthetic Data

## Purpose

This directory contains AI-generated data created for training, fine-tuning, and evaluation of the AP Police LLM. Synthetic data is used to augment limited real data and create diverse training examples.

## Allowed Data

- AI-generated Q&A pairs
- Synthetic FIR drafts
- Generated complaint summaries
- Artificial conversation examples
- Synthetic Telugu-English translations
- Generated legal reference questions
- Synthetic document summaries

## Prohibited Data

- Synthetic data based on real cases
- Synthetic data containing real names or identifiers
- Synthetic data that could be mistaken for real data
- Synthetic data without proper labeling
- Any data not clearly marked as synthetic

## Synthetic Data Generation Rules

1. **Never base synthetic data on real cases**
   - Use completely fictional scenarios
   - Do not adapt real case details
   - Create entirely original content

2. **Use fictional identifiers**
   - Fictional names (not real names)
   - Fictional addresses
   - Fictional case numbers
   - Fictional dates

3. **Clearly label as synthetic**
   - Include `synthetic: true` in metadata
   - Use prefix "SYN-" for IDs
   - Document generation method

4. **Validate quality**
   - Check for factual consistency
   - Verify Telugu language quality
   - Ensure format compliance
   - Test for unintended patterns

## Expected Formats

```
synthetic/
├── dataset_name/
│   ├── data.jsonl          # JSON Lines format
│   ├── metadata.json       # Dataset metadata
│   ├── generation_config.json  # Generation parameters
│   └── README.md           # Dataset description
```

### Metadata Format

```json
{
  "dataset_name": "string",
  "version": "string",
  "created_at": "ISO-8601",
  "source": "synthetic",
  "classification": "synthetic",
  "total_samples": 0,
  "description": "string",
  "generation_method": "string",
  "base_model": "string",
  "synthetic": true
}
```

### Generation Config

```json
{
  "method": "template|llm_based|hybrid",
  "base_model": "string",
  "parameters": {
    "temperature": 0.7,
    "top_p": 0.9,
    "max_length": 512
  },
  "seed": 42,
  "validation_passed": true
}
```

## Generation Methods

### Template-Based

- Use predefined templates
- Fill with fictional data
- Ensure format consistency
- Good for structured outputs

### LLM-Based

- Use language models to generate
- Provide prompts and constraints
- Validate outputs
- Good for diverse examples

### Hybrid

- Combine template and LLM approaches
- Use templates for structure
- Use LLM for content
- Best of both methods

## Quality Checklist

Before committing synthetic data:

- [ ] All data is clearly marked as synthetic
- [ ] No real names or identifiers are used
- [ ] No real case details are referenced
- [ ] Format is consistent and valid
- [ ] Metadata is complete
- [ ] Generation config is documented
- [ ] Sample quality has been verified
- [ ] Telugu content has been reviewed (if applicable)

## Example Use Cases

### FIR Drafting Training

```json
{
  "id": "SYN-FIR-001",
  "input": "A theft occurred at a jewelry shop on Main Street...",
  "output": "FIR No: [SYNTHETIC]\nDate: [SYNTHETIC]\n...",
  "metadata": {
    "synthetic": true,
    "crime_type": "theft",
    "language": "en"
  }
}
```

### Knowledge Search Training

```json
{
  "id": "SYN-QA-001",
  "input": "What is the procedure for filing an FIR?",
  "output": "The procedure for filing an FIR involves...",
  "metadata": {
    "synthetic": true,
    "topic": "fir_procedure",
    "language": "en"
  }
}
```

## Notes

- Synthetic data is the safest option for development
- Always validate synthetic data quality
- Document generation process thoroughly
- Regular review of synthetic data effectiveness
- Can be used freely for testing and development
