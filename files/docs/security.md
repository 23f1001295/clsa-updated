# Security Policies & Best Practices

## No Secrets in Frontend
- All credentials, keys, and secrets are kept server-side (.env, secret manager).
- Never expose LLM API keys or DB credentials to the frontend bundle.

## Backend Security
- All admin endpoints (`/api/ingest`, etc.) require API key/token auth; see `.env.example`.
- All sensitive APIs are CORS locked to allowed frontend origin.
- Rate-limiting via Redis/burst logic on costly endpoints (`/api/llm/analyze` etc).

## Storage
- All PDFs and extracted files in object storage (minio/S3), never in public web folder.
- Sample `.env.example` provided, never check real creds.

## Secrets Management
- For prod, recommend GCP/AWS/GitHub secrets with sealed envfiles or secret manager integration.
- API keys are passed from secret manager to backend Docker containers at runtime.

## Observability & Audit
- All LLM calls, schema executions, and admin actions are timestamped and logged.
- App logs redact or omit secrets by default.

## Compliance
- Use HTTPS/TLS in all external-facing endpoints.
- All user data (logs, research, uploads) is stored with access controls.

## See Also
- [`infra/k8s/`](../infra/k8s/) (deployment security)
- [`ARCHITECTURE.md`](../ARCHITECTURE.md)