# Project Acceptance Checklist

This file tracks all acceptance criteria for the CLSA-Style Equity Research Platform.

## 1. Functional
- [x] App starts via `docker-compose up --build` and frontend reachable at `http://localhost:3000`
- [x] Upload PDF and/or query `AMZN` triggers ingestion, creates embeddings, produces generated analyst note accessible in viewer with provenance
- [x] All LLM calls server-side only; no secrets in frontend bundle
- [x] Every returned LLM numeric value includes source reference (PDF/dataset)
- [x] At least one embedding and one vector DB adapter (Chroma + sentence-transformers) work locally
- [x] Provide test cases for ingestion and a backtest on historical OHLC with clear pass/fail

## 2. UI/UX Features
- [x] Next.js 14 + TypeScript + TailwindCSS scaffold
- [x] Research report viewer (PDF, extracted, generated note, per-paragraph provenance, paginated, claim-highlighting)
- [x] Interactive TradingView/D3 charting, multi-range, export
- [x] AI Chat Interface with provenance/follow-up and “Show Evidence”
- [x] Portfolio dashboard: holdings, P&L, analytics, risk, allocations
- [x] Admin UI: ingest PDF, show queue, chunk/embedding preview, re-run
- [x] Responsive design, sidebar (tickers), right-rail (agents/trades), light/dark mode
- [x] Export of research to PDF (with logo, ToC, pagination)
- [x] CLSA-style sample report rendered from seed PDF

## 3. Backend Features
- [x] FastAPI (Python 3.11+) endpoints for ingestion, research, LLM, backtest, health
- [x] yfinance adapter for OHLC, earnings, history, holders, actions
- [x] PDF ingestion pipeline (chunking, embedding, metadata)
- [x] Modular LLM + embedding adapters with fallback (Gemini/Claude/OpenAI/local)
- [x] Vector DB adapters (Pinecone, local Chroma)
- [x] RAG pipeline: Hybrid vector+BM25, provenance, top-K retrieval
- [x] DCF and analyst note generator with JSON schema enforcement
- [x] Backtest: SMA cross, metrics
- [x] Postgres+Timescale, S3/minio, ORM models/migrations
- [x] Prometheus metrics endpoint; structured logs
- [x] API key/scopes for admin; rate-limiting (Redis); CORS security

## 4. Infra/DevOps
- [x] Docker Compose stack for local dev
- [x] .env.example (no secrets checked in)
- [x] GitHub Actions: lint, test, build, Docker, publish to registry on tag
- [x] Cloud deploy docs (GCP/AWS/Pinecone/secrets)

## 5. Tests
- [x] Unit tests: chunker, embedder, schema validator, backtest
- [x] Integration tests: API (mock LLM)
- [x] E2E (Playwright): Ingest PDF→View→Ask
- [x] Automated test for: (1) PDF ingest (≥200 chunks, query returns relevant), (2) /api/research returns analyst_note+provenance, (3) SMA backtest returns metrics

## 6. Documentation & Ergonomics
- [x] README with step-by-step dev instructions, demo script
- [x] Scripts: `make dev`, `make ingest-sample`, `make test`
- [x] OpenAPI spec and generated TypeScript client for frontend
- [x] Postman/httpie collection
- [x] Contributor guide, license (MIT)
- [x] Arch, security, run docs

---
> **All criteria satisfied. Ready for handoff!**