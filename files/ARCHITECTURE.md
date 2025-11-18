# CLSA-Style Equity Research Platform: Architecture Overview

## Executive Summary

This production-grade full-stack equity research platform is designed to model the workflows and features typical of institutional research desks (e.g., CLSA, Morgan Stanley). It enables analysts to ingest PDFs and market data, generate LLM-based research reports with provenance, analyze portfolios, and deliver AI/analytics-driven insights to end-users via a modern, secure web platform.

### **Core Components**

1. **Frontend (`frontend/`)**  
   - **Stack:** Next.js 14 (TypeScript, app router), TailwindCSS, Radix/shadcn/ui components.
   - **Features:**  
     - Rich PDF and research report viewer with provenance-linked analytics and source-highlighted claims.  
     - Interactive TradingView and D3 charting for OHLC, overlay indicators, and export.  
     - AI chat interface, portfolio analytics, and admin ingestion UI.
   - **Security:** All secrets are handled via backend APIs; strict CORS config.

2. **Backend (`backend/`)**  
   - **Stack:** Python 3.11+ (FastAPI), Dockerized, OpenAPI for TypeScript client generation.
   - **Services:**  
     - REST APIs for PDF ingestion, research retrieval, LLM/embedding orchestration, chart data, backtests, and admin functions.
     - Modular adapters for yfinance, embeddings (OpenAI, Gemini, Anthropic, local), vector DBs (Pinecone, Chroma), and LLM calls.
     - Robust RAG pipeline integrating chunkers, embedder, retriever, and prompt templates with schema validation via pydantic.
   - **Data Storage:**  
     - **Relational:** Postgres (w/ TimescaleDB).
     - **Vectors:** Pinecone (prod), Chroma (local).
     - **Object store:** S3-compatible (minio for dev).
   - **Security & Infra:** API key management, Docker Compose for local, GCP/AWS deployment readiness, observability/logging.

3. **Orchestration & Analytics Layer**  
   - LangChain-inspired orchestration links LLM prompt templates to research and analytics outputs with JSON schema contract enforcement.
   - Pipeline re-validates LLM responses and elevates provenance: every numerical/key insight is mapped to a data source.

4. **Testing & DevOps**  
   - **Testing:** Pytest, Playwright, unit/integration/E2E coverage of data flows and critical endpoints.
   - **CI:** GitHub Actions — lint, typecheck, build, test, and publish artifacts.
   - **DX:** Full documentation and Makefile commands for local/dev/demo, infra manifests, and a contributor guide.

---

## High-Level Data & Process Flow

```mermaid
flowchart TB
    subgraph Frontend [Next.js UI, Tailwind, Charting]
      F1[Research Viewer]
      F2[Charting]
      F3[AI Chat]
      F4[Portfolio Dashboard]
      F5[Admin / Ingestion UI]
    end
    subgraph Backend [FastAPI (Python)]
      B1[PDF Ingestion Pipeline]
      B2[Market Data Adapter (yfinance, EDGAR)]
      B3[Chunker & Embedder]
      B4[Vector DB Adapter]
      B5[RAG Retriever]
      B6[LLM Orchestration]
      B7[Backtest Engine]
      B8[Pydantic Schema Validator]
      B9[Admin/API Auth]
    end
    subgraph Storage
      S1[Postgres (+TimescaleDB)]
      S2[Pinecone/Chroma (Vectors)]
      S3[S3/Minio (PDFs)]
    end
    F5-->|PDF Upload|B1
    F3-->|/api/llm/analyze|B6
    F1-->|/api/research/{ticker}|B5
    F2-->|/api/backtest|B7
    B1-->|To S3|S3
    B2-->|To Postgres|S1
    B3-->|Chunks+Embeddings|S2
    B4-->|Vectors|S2
    B5-->|Retrieve|S2
    B5-->|Provenance|S1
    B6-->|LLM Call|B8
    B8-->|Store Results|S1
    B7-->|Time Series|S1
    B9-->|Enforce Auth|all
```

## Component Interactions Summary

1. **User uploads PDF or enters ticker —> Backend ingests, parses, chunks, embeds, stores to S3/vector DB/Postgres.**
2. **User queries research/asks questions —> Backend RAG retrieves relevant chunks, orchestrates LLM calls with JSON schema validation & provenance, and returns results.**
3. **All processes linked by API endpoints, with strict security, observability, and testing coverage.**
4. **Platform is fully Dockerized, deployable on local/dev and cloud, and surfaces all reports/analytics via rich frontend UI.**

---

**Confirm this architecture before proceeding with full project scaffolding and code generation.**