# Architecture Overview

See [ARCHITECTURE.md](../ARCHITECTURE.md) (top level).

- Frontend: Next.js, TS, Tailwind, shadcn, storybook, research/analytics/report/portfolio/admin UIs
- Backend: FastAPI, adapters, strict schema, async, extensible, audit trail, async tasks via Redis
- Data: Postgres, TimescaleDB, Pinecone/Chroma, Minio/S3; all Dockerized
- Test & CI: Pytest, Playwright, GH Actions, lint/typecheck/build/test, tagged pushes → registry

Each service is modular, observable, and can be swapped for cloud-native/cost-optimized equivalents.

> See [`ARCHITECTURE.md`](../ARCHITECTURE.md) for diagram and summary.
