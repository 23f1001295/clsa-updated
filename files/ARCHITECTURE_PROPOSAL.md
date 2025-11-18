# Equity Research Platform - Architecture Proposal

## Executive Summary

This production-ready equity research platform is a full-stack microservice that transforms a single ticker input into institutional-grade research reports through a sophisticated multi-agent AI orchestration pipeline. The system is designed as a monorepo with clear separation between frontend (Next.js), backend (FastAPI), infrastructure (Docker Compose), and testing (pytest + Playwright).

**Core Flow**: User enters ticker → Backend queues async job → Multi-agent pipeline fetches data (yfinance, EDGAR), ingests PDFs, performs RAG retrieval, orchestrates 7 specialized AI agents (Data Engineer, Quant, Fundamentals, Sentiment, Valuation, Editor, Validator) → Generates Executive Summary + Full Report with line-level provenance → Produces downloadable PDF → Returns results via job status API.

**Key Components**:
- **Frontend**: Next.js app router with ticker input, autocomplete, report viewer with expandable evidence, TradingView/D3 charts, PDF export
- **Backend**: FastAPI with async job queue (Redis), ingestion pipeline (EDGAR + PDF parsing), multi-agent LLM orchestration, validation, PDF generation
- **Data Layer**: Postgres+TimescaleDB (metadata + OHLC), MinIO/S3 (PDFs), Pinecone/Chroma (vectors), Redis (cache + queue)
- **LLM Strategy**: Gemini 2.5 Pro (long-context synthesis), Claude Sonnet 4 (agent orchestration), OpenAI (embeddings), with pluggable adapters
- **Security**: All LLM calls server-side, API keys in env/secrets, CORS protection, rate limiting, human-in-loop review flag

**Provenance System**: Every numeric claim links to source (PDF + page + table_id) with confidence scores. Validator agent cross-checks LLM outputs against data store and flags unverified claims. All evidence stored with hash-based deduplication.

**Deployment**: Docker Compose for local dev (all services), production-ready for GCP Cloud Run / AWS ECS with CloudSQL, feature flags for CI (mock LLM mode), comprehensive logging and audit trails.

The architecture supports horizontal scaling, cost control via rate limits and budgets, and maintains institutional-quality output through multi-stage validation and human review workflows.

## Architecture Diagram

```mermaid
graph TB
    subgraph Frontend["Frontend (Next.js + TypeScript)"]
        UI1["Home: Ticker Input<br/>Autocomplete"]
        UI2["Report Viewer<br/>/report/[ticker]"]
        UI3["Components:<br/>EvidencePopover<br/>PDFViewer<br/>Chart<br/>ExportPDF"]
    end

    subgraph Backend["Backend (FastAPI + Python 3.11+)"]
        API1["POST /api/generate-report<br/>GET /api/report/{job_id}"]
        API2["GET /api/ohlc/{ticker}"]
        API3["POST /api/ingest/pdf<br/>GET /api/sources/{id}"]
        API4["POST /api/backtest<br/>GET /api/health"]
        
        subgraph Pipeline["Report Generation Pipeline"]
            Queue["Job Queue<br/>(Redis)"]
            Ingest["Ingestion Agent<br/>(EDGAR + PDF)"]
            Chunk["Chunker & Embedder<br/>(2-3k tokens)"]
            Retriever["RAG Retriever<br/>(Vector + BM25)"]
            
            subgraph Agents["Multi-Agent Orchestration"]
                DE["Data Engineer Agent<br/>(OHLC, Fundamentals)"]
                Quant["Quant Agent<br/>(Technical Indicators)"]
                Fund["Fundamentals Agent<br/>(DCF Inputs)"]
                Sent["Sentiment Agent<br/>(News, Social)"]
                Val["Valuation Agent<br/>(DCF + Comps)"]
                Editor["Editor Agent<br/>(Gemini 2.5 Pro)<br/>Final Report Synthesis"]
                Validator["Validator Agent<br/>(Schema + Numeric Checks)"]
            end
            
            PDFGen["PDF Generator<br/>(WeasyPrint/wkhtmltopdf)"]
        end
    end

    subgraph Data["Data Stores"]
        PG["Postgres + TimescaleDB<br/>(Metadata, OHLC, Jobs)"]
        S3["MinIO/S3<br/>(PDFs, Reports)"]
        Vec["Pinecone/Chroma<br/>(Vectors)"]
        Redis["Redis<br/>(Cache + Queue)"]
    end

    subgraph External["External APIs"]
        YF["yfinance<br/>(Market Data)"]
        EDGAR["SEC EDGAR API<br/>(10-K, 10-Q)"]
        LLM1["Gemini 2.5 Pro<br/>(Long Context)"]
        LLM2["Claude Sonnet 4<br/>(Agents)"]
        LLM3["OpenAI<br/>(Embeddings)"]
    end

    subgraph Infra["Infrastructure"]
        DC["Docker Compose<br/>(Local Dev)"]
        Prod["GCP/AWS<br/>(Production)"]
    end

    UI1 -->|"Submit Ticker"| API1
    UI2 -->|"Poll Status"| API1
    UI2 -->|"Fetch OHLC"| API2
    UI3 -->|"Download PDF"| API1
    
    API1 --> Queue
    Queue --> Ingest
    Ingest -->|"Fetch Data"| YF
    Ingest -->|"Fetch Filings"| EDGAR
    Ingest -->|"Store PDFs"| S3
    Ingest -->|"Metadata"| PG
    
    Ingest --> Chunk
    Chunk -->|"Embeddings"| Vec
    Chunk -->|"Chunks"| PG
    
    Queue --> Retriever
    Retriever --> Vec
    Retriever -->|"Top-K Chunks"| Agents
    
    Queue --> DE
    DE -->|"OHLC Data"| PG
    DE -->|"Fundamentals"| YF
    
    Queue --> Quant
    Quant -->|"Indicators"| PG
    
    Queue --> Fund
    Fund -->|"Financials"| PG
    
    Queue --> Sent
    Sent -->|"News/Social"| YF
    
    Queue --> Val
    Val -->|"DCF + Comps"| PG
    
    DE --> Editor
    Quant --> Editor
    Fund --> Editor
    Sent --> Editor
    Val --> Editor
    Retriever -->|"Evidence"| Editor
    
    Editor -->|"Long Context"| LLM1
    Editor -->|"Agent Tasks"| LLM2
    Editor -->|"Embeddings"| LLM3
    
    Editor --> Validator
    Validator -->|"Schema Check"| PG
    Validator -->|"Numeric Validation"| PG
    
    Validator --> PDFGen
    PDFGen -->|"Store PDF"| S3
    PDFGen -->|"Report JSON"| PG
    
    API2 -->|"Query OHLC"| PG
    API2 -->|"Fallback"| YF
    API3 -->|"Upload/Retrieve"| S3
    API4 -->|"Backtest"| PG
    
    Queue --> Redis
    API1 --> Redis
    
    DC --> Backend
    DC --> Data
    Prod --> Backend
    Prod --> Data

    style Frontend fill:#e1f5ff
    style Backend fill:#fff4e1
    style Data fill:#e8f5e9
    style External fill:#fce4ec
    style Infra fill:#f3e5f5
    style Agents fill:#fff9c4
```

## Data Flow Sequence

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant API
    participant Queue
    participant Ingest
    participant Agents
    participant Editor
    participant Validator
    participant PDFGen
    participant DB
    participant VecDB
    participant S3

    User->>Frontend: Enter Ticker "RIL"
    Frontend->>API: POST /api/generate-report
    API->>Queue: Create Job
    API->>Frontend: Return job_id
    
    Queue->>Ingest: Start Ingestion
    Ingest->>External: Fetch EDGAR 10-K/10-Q
    Ingest->>External: Fetch yfinance data
    Ingest->>S3: Store PDFs
    Ingest->>DB: Store metadata
    
    Ingest->>Chunk: Parse & Chunk PDFs
    Chunk->>VecDB: Store embeddings
    Chunk->>DB: Store chunks with provenance
    
    Queue->>Agents: Parallel Agent Execution
    Agents->>DB: Fetch data
    Agents->>VecDB: RAG retrieval
    Agents->>External: LLM calls (Claude/Gemini)
    Agents->>DB: Store agent outputs
    
    Agents->>Editor: Structured inputs
    Editor->>External: Gemini 2.5 Pro (synthesis)
    Editor->>DB: Draft report with provenance
    
    Editor->>Validator: Validate schema + numerics
    Validator->>DB: Cross-check against data
    Validator->>Editor: Flagged issues
    
    Validator->>PDFGen: Generate PDF
    PDFGen->>S3: Store PDF
    PDFGen->>DB: Update job status
    
    Frontend->>API: GET /api/report/{job_id}
    API->>DB: Fetch report
    API->>Frontend: Return report JSON + PDF URL
    Frontend->>User: Display report
```

## Component Details

### Frontend Structure
```
frontend/
├── app/
│   ├── page.tsx              # Home with ticker input + autocomplete
│   ├── report/[ticker]/
│   │   └── page.tsx          # Report viewer
│   └── layout.tsx
├── components/
│   ├── TickerInput.tsx       # Autocomplete input
│   ├── ReportViewer.tsx      # Main report display
│   ├── ExecutiveSummary.tsx  # Summary card
│   ├── EvidencePopover.tsx   # Provenance viewer
│   ├── PDFViewer.tsx         # PDF display from S3
│   ├── Chart.tsx             # TradingView/D3 chart
│   └── ExportPDF.tsx         # PDF download button
└── lib/
    └── api.ts                # API client
```

### Backend Structure
```
backend/
├── api/
│   ├── routes.py             # Main router
│   ├── report.py             # Report generation endpoints
│   ├── ohlc.py               # OHLC data endpoint
│   ├── ingest.py             # PDF ingestion
│   ├── sources.py            # Source retrieval
│   └── backtest.py           # Backtesting
├── core/
│   ├── agents/
│   │   ├── data_engineer.py  # Data fetching agent
│   │   ├── quant.py           # Technical analysis agent
│   │   ├── fundamentals.py    # Financial analysis agent
│   │   ├── sentiment.py       # Sentiment agent
│   │   ├── valuation.py       # DCF + comps agent
│   │   ├── editor.py          # Report synthesis agent
│   │   └── validator.py       # Validation agent
│   ├── ingestion/
│   │   ├── edgar_client.py    # SEC EDGAR API
│   │   ├── pdf_parser.py      # PDF extraction
│   │   ├── chunker.py         # Text chunking
│   │   └── embedder.py        # Embedding generation
│   ├── retrieval/
│   │   └── rag_retriever.py   # Vector + BM25 retrieval
│   ├── llm/
│   │   ├── adapters.py        # LLM provider adapters
│   │   └── orchestrator.py    # Multi-agent coordinator
│   ├── pdf/
│   │   └── generator.py       # PDF generation
│   └── validation/
│       └── schema_validator.py # Pydantic validation
├── models/
│   ├── schemas.py             # Pydantic models
│   └── orm_models.py           # SQLAlchemy models
├── tasks/
│   └── report_generation.py   # Celery/async task
└── utils/
    ├── cache.py                # Redis caching
    └── rate_limit.py           # Rate limiting
```

### Infrastructure
```
infra/
├── docker-compose.yml         # Local dev stack
├── Dockerfile.backend         # Backend image
├── Dockerfile.frontend        # Frontend image
└── deploy/
    ├── gcp/
    │   └── cloud-run.yaml     # GCP deployment
    └── aws/
        └── ecs-task-def.json   # AWS deployment
```

### Testing
```
tests/
├── unit/
│   ├── test_ingestion.py
│   ├── test_agents.py
│   ├── test_validation.py
│   └── test_pdf_generation.py
├── integration/
│   └── test_report_pipeline.py
└── e2e/
    └── test_ril_demo.spec.ts  # Playwright E2E
```

## Key Design Decisions

1. **Async Job Queue**: Report generation is async to handle long-running LLM calls (30-60s). Users poll for status.

2. **Multi-Agent Architecture**: Specialized agents run in parallel, then Editor agent synthesizes. This enables better provenance tracking and modularity.

3. **Provenance-First**: Every numeric claim must have source. Validator agent enforces this and flags unverified claims.

4. **Pluggable LLM Adapters**: Support multiple providers with fallbacks. Feature flags allow mock mode for CI.

5. **Dual Vector DB Strategy**: Pinecone for production, Chroma for local dev. Same adapter interface.

6. **Human-in-Loop**: Reports default to "draft" mode. Production requires analyst sign-off before "publish".

7. **Cost Control**: Rate limiting, monthly budgets, token counting, and logging for audit.

---

**Status**: Awaiting approval to proceed with full implementation.

