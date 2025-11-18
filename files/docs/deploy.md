# Cloud Deployment Guide

## GCP/GKE or AWS/ECS/CloudRun

### 1. Prerequisites

- GCP or AWS project, project IAM setup
- CloudSQL/Postgres database provisioned
- S3-compatible object store (AWS S3, GCS+Minio, etc)

### 2. Container Registry

- Build/push images:
  ```bash
  docker-compose build
  # Tag and push images as needed, e.g.
  docker tag clsa_backend gcr.io/PROJECT-ID/clsa-backend:latest
  ```

### 3. Database & Storage

- Provision managed PostgresSQL (enable TimescaleDB if possible)
- Create S3 bucket for PDFs
- Configure secrets (see .env.example)

### 4. Vector DB

- Use Pinecone cloud for production; Chroma for cost-saving/local/dev.
- Set VECTOR_DB_PROVIDER and relevant keys in env

### 5. Secret Management

- Use Secret Manager (GCP/AWS), or GitHub Actions Environment Secrets

### 6. Deploy

- Cloud Run: Point deployments to pushed container images, configure env/secrets.
- Kubernetes: Example manifests in `infra/k8s/` (edit image/tag/env as needed).

### 7. Post-Deploy

- Run migrations: `python scripts/migrate.py`
- Seed (optional): `make ingest-sample`
- Connect CloudSQL via private IP/SSL

---

- More in [`infra/`](../infra/)