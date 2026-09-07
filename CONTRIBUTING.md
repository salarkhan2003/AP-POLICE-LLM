# Contributing to AP Police LLM

Thank you for contributing to the AP Police LLM project. This document outlines the standards and procedures for contributing.

## Code of Conduct

- Maintain professionalism and confidentiality
- Do not commit any real police data, personal information, or credentials
- Follow responsible disclosure for security issues
- Respect the sensitivity of law enforcement AI applications

## Getting Started

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Set up the development environment: `make setup`
4. Make your changes
5. Run tests: `make test`
6. Run linter: `make lint`
7. Submit a pull request

## Development Environment

```bash
# Setup
make setup
cp .env.example .env

# Start services
make docker-up

# Run backend
make backend

# Run tests
make test
```

## Code Standards

### Python

- Python 3.12+
- Follow PEP 8 (enforced by Ruff)
- Use type hints
- Write docstrings for public interfaces
- Keep functions focused and testable

### Formatting

```bash
make format    # Auto-format code
make lint      # Check for issues
```

### Testing

- Write tests for new functionality
- Tests live in `tests/` directories within each module
- Use pytest and pytest-asyncio
- Aim for meaningful coverage, not just numbers

### Commit Messages

Use clear, descriptive commit messages:

```
feat: add document chunking interface
fix: handle empty document metadata
docs: update RAG strategy documentation
test: add embedding service tests
refactor: extract common validation logic
```

## Security Guidelines

### Never Commit

- `.env` files or real environment variables
- API keys, tokens, or credentials
- Real police data or personal information
- Model weights (unless explicitly intended)
- Certificates or private keys

### Always

- Use environment variables for secrets
- Validate and sanitize inputs
- Follow least-privilege principles
- Log access without exposing sensitive content
- Review code for data leakage before committing

## Data Sensitivity

This project handles law enforcement data. All contributors must:

1. Never commit real police records
2. Never fabricate or simulate real criminal data
3. Use synthetic data for development and testing
4. Follow the data governance policies in `docs/data-governance.md`
5. Report any accidental data exposure immediately

## Pull Request Process

1. Ensure all tests pass
2. Ensure linter passes with no errors
3. Update documentation if changing interfaces
4. Add tests for new functionality
5. Request review from maintainers
6. Address review feedback

## Architecture Decisions

Significant architectural changes require:

1. An Architecture Decision Record (ADR) in `docs/decisions/`
2. Discussion with the team
3. Documentation updates
4. Implementation plan

## Questions?

Open an issue or reach out to the maintainers.
