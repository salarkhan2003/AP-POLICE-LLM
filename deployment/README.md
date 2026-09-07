# Deployment Module

## Overview

The deployment module contains Docker configurations, docker-compose files, and deployment documentation for the AP Police LLM system.

## Structure

```
deployment/
├── README.md
├── docker/
│   ├── Dockerfile.backend      # Backend Docker image
│   └── Dockerfile.frontend     # Frontend Docker image
├── compose/
│   ├── docker-compose.yml      # Local development compose
│   └── docker-compose.prod.yml # Production compose (future)
├── configs/
│   ├── nginx.conf              # Nginx configuration
│   └── postgresql.conf         # PostgreSQL configuration
└── monitoring/
    └── prometheus.yml          # Prometheus configuration (future)
```

## Local Development

### Prerequisites

- Docker
- Docker Compose

### Start Services

```bash
# Using Make
make docker-up

# Using Docker Compose directly
cd deployment/compose
docker-compose up -d
```

### Stop Services

```bash
# Using Make
make docker-down

# Using Docker Compose directly
cd deployment/compose
docker-compose down
```

### View Logs

```bash
# Using Make
make docker-logs

# Using Docker Compose directly
cd deployment/compose
docker-compose logs -f
```

## Services

| Service | Port | Description |
|---------|------|-------------|
| backend | 8000 | FastAPI backend |
| frontend | 3000 | Next.js frontend |
| postgres | 5432 | PostgreSQL database |

## Architecture Notes

### Current (Development)

```
┌─────────────┐     ┌─────────────┐
│  Frontend   │────▶│   Backend   │
│  (Next.js)  │     │  (FastAPI)  │
└─────────────┘     └──────┬──────┘
                           │
                    ┌──────▼──────┐
                    │  PostgreSQL  │
                    │  + pgvector  │
                    └─────────────┘
```

### Future (Production)

```
┌─────────────┐
│   Nginx     │ (Reverse Proxy)
└──────┬──────┘
       │
┌──────▼──────┐     ┌─────────────┐
│  Frontend   │     │   Backend   │
│  (Next.js)  │     │  (FastAPI)  │
└─────────────┘     └──────┬──────┘
                           │
              ┌────────────┼────────────┐
              │            │            │
       ┌──────▼──────┐ ┌──▼───┐ ┌─────▼─────┐
       │  PostgreSQL  │ │ Redis│ │ GPU Server│
       │  + pgvector  │ │      │ │ (Future)  │
       └─────────────┘ └──────┘ └───────────┘
```

## Future Considerations

### GPU Inference Server

- Dedicated GPU for model serving
- Model caching and management
- Batch inference optimization
- Auto-scaling based on load

### Model Serving

- Model versioning
- A/B testing support
- Canary deployments
- Rollback capabilities

### Private Cloud / On-Prem

- Kubernetes deployment
- Helm charts
- Persistent storage
- Network policies

### Secrets Management

- HashiCorp Vault integration
- Kubernetes secrets
- Environment-based configuration
- Secret rotation

### Logging

- Centralized logging (ELK stack)
- Structured logging
- Log retention policies
- Audit log aggregation

### Monitoring

- Prometheus metrics
- Grafana dashboards
- Alerting rules
- Performance monitoring

### Network Isolation

- Internal networks for services
- Public-facing only Nginx
- Database in private network
- API gateway for external access

## Troubleshooting

### Port Conflicts

If ports are already in use:

```bash
# Check what's using the port
netstat -ano | findstr :8000

# Change port in docker-compose.yml or .env
```

### Database Connection

Ensure PostgreSQL is running and accessible:

```bash
# Check container status
docker-compose ps

# Check logs
docker-compose logs postgres
```

### Memory Issues

For GPU inference, ensure adequate memory:

- Backend: 8GB+ RAM
- Model serving: GPU with 16GB+ VRAM
