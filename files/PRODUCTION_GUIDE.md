# Production-Ready Equity Research Platform - Implementation Guide

## Overview

This production-ready equity research microservice generates CLSA/Morgan-Stanley/Bernstein-grade research reports using a multi-agent AI orchestration system. A single input (ticker or company name) triggers a comprehensive backend pipeline that produces Executive Summary + Full Report with downloadable PDF.

## Architecture

### Backend Components

1. **Multi-Agent LLM Orchestration** (`backend/core/multi_agent_orchestrator.py`)
   - **Financial Analyst Agent**: Analyzes financial statements, ratios, and valuation
   - **Technical Analyst Agent**: Performs technical analysis with indicators
   - **Business Analyst Agent**: Analyzes business model, industry, and competitive position
   - **Risk Analyst Agent**: Identifies and assesses risks
   - All agents work in parallel for efficiency

2. **LLM Provider Adapters** (`backend/core/llm_adapter.py`)
   - Supports OpenAI, Anthropic Claude, and Google Gemini
   - All API keys stored server-side only
   - Automatic JSON schema validation

3. **Financial Calculation Engine** (`backend/core/financial_calculator.py`)
   - DCF (Discounted Cash Flow) valuation
   - DCF sensitivity analysis (WACC and growth rate scenarios)
   - Financial metrics and ratios calculation

4. **Technical Analysis Engine** (`backend/core/technical_analyzer.py`)
   - Calculates SMA, RSI, MACD, Bollinger Bands
   - Identifies support/resistance levels
   - Generates trade recommendations (entry/target/stop-loss)

5. **Sentiment Analysis** (`backend/core/sentiment_analyzer.py`)
   - News sentiment analysis
   - Social media sentiment
   - Analyst consensus

6. **PDF Generator** (`backend/core/pdf_generator.py`)
   - Professional PDF reports with formatting
   - Includes all sections, charts, and tables
   - Downloadable via API endpoint

7. **Enhanced yfinance Adapter** (`backend/core/yfinance_adapter.py`)
   - Comprehensive market data fetching
   - Financial statements, earnings, holders
   - OHLC data for technical analysis

### Frontend Components

1. **Research Viewer** (`frontend/components/ResearchViewer.tsx`)
   - Professional UI for displaying research reports
   - Real-time report generation
   - PDF download functionality
   - Evidence and provenance display

## API Endpoints

### Generate Research Report
```
GET /api/research/{ticker}?company_name={optional}
```
Returns comprehensive research report with:
- Executive Summary
- Full Report Sections (Business, Financial, Technical, Risk)
- Financial Metrics
- DCF Analysis
- Technical Indicators
- Trade Recommendations
- Sentiment Analysis
- Evidence & Provenance

### Download PDF
```
GET /api/research/{ticker}/pdf
```
Downloads PDF version of the research report.

## Environment Variables

Create a `.env` file with the following:

```bash
# LLM Provider (choose one)
LLM_PROVIDER=openai  # or "anthropic" or "gemini"
OPENAI_API_KEY=your_openai_key
# ANTHROPIC_API_KEY=your_anthropic_key
# GOOGLE_API_KEY=your_google_key

# Embeddings
EMBEDDINGS_PROVIDER=sentence-transformers  # or "openai"

# Vector DB
VECTOR_DB_PROVIDER=chroma  # or "pinecone"
CHROMA_PATH=./vectors

# Database
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/clsa
REDIS_URL=redis://localhost:6379/0

# S3/Object Storage
S3_ENDPOINT=http://localhost:9000
S3_BUCKET=clsa-pdfs

# CORS
ALLOWED_ORIGINS=http://localhost:3000
```

## Installation & Setup

### Backend Dependencies

The system requires Python 3.11+ with the following packages (see `backend/requirements.txt`):

```bash
pip install fastapi uvicorn pydantic python-dotenv
pip install openai anthropic google-generativeai
pip install yfinance pandas numpy
pip install sentence-transformers chromadb
pip install reportlab fpdf2
pip install pdfplumber PyMuPDF
```

### Frontend Dependencies

```bash
cd frontend
npm install
```

### Running the System

1. **Start infrastructure** (Postgres, Redis, MinIO):
```bash
docker-compose up -d db redis minio
```

2. **Start backend**:
```bash
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

3. **Start frontend**:
```bash
cd frontend
npm run dev
```

4. **Access the application**:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

## Usage

1. **Generate Research Report**:
   - Navigate to http://localhost:3000/research
   - Enter a ticker symbol (e.g., "AAPL", "MSFT", "RIL")
   - Optionally provide company name
   - Click "Generate Report"
   - Wait 30-60 seconds for comprehensive report generation

2. **Download PDF**:
   - After report is generated, click "Download PDF"
   - PDF includes all sections, metrics, and analysis

## Report Structure

Each research report includes:

1. **Executive Summary**
   - Investment thesis
   - Key drivers and risks
   - Rating and price target
   - Recommendation

2. **Business & Industry Analysis**
   - Company overview
   - Industry dynamics
   - Competitive position
   - Growth opportunities

3. **Financial Analysis**
   - Revenue trends
   - Profitability analysis
   - Balance sheet strength
   - Valuation metrics

4. **Technical Analysis**
   - Trend analysis
   - Support/resistance levels
   - Momentum indicators
   - Trading strategy

5. **Risk Analysis**
   - Business risks
   - Financial risks
   - Market risks
   - Regulatory risks

6. **DCF Valuation**
   - Base case fair value
   - Sensitivity analysis
   - Scenario analysis (bull/base/bear)

7. **Trade Recommendations**
   - Entry price
   - Target price
   - Stop loss
   - Risk-reward ratio
   - Position sizing

8. **Sentiment Analysis**
   - Overall sentiment
   - News sentiment
   - Social sentiment
   - Analyst consensus

9. **Evidence & Provenance**
   - All claims backed by source documents
   - Page-level citations
   - Confidence scores

## Security

- **All LLM calls are server-side only**
- **No API keys in frontend**
- **CORS protection**
- **API key authentication for admin endpoints**

## Performance

- Report generation: 30-60 seconds
- Parallel agent execution for efficiency
- Caching recommended for production
- Async/await throughout for non-blocking operations

## Production Deployment

1. **Set environment variables** in production environment
2. **Use production LLM provider** (OpenAI recommended)
3. **Configure vector DB** (Pinecone for production)
4. **Set up monitoring** and logging
5. **Enable rate limiting** via Redis
6. **Use production database** (PostgreSQL with TimescaleDB)
7. **Configure S3** for PDF storage

## Troubleshooting

### LLM Provider Errors
- Ensure API key is set correctly
- Check API quota/limits
- Verify provider is accessible

### Data Fetching Errors
- Check internet connectivity
- Verify ticker symbol is valid
- Some tickers may have limited data

### PDF Generation Errors
- Ensure reportlab is installed
- Check file permissions

## Next Steps

1. **Add more data sources**: Bloomberg, FactSet, EDGAR
2. **Enhance sentiment analysis**: Real news/social APIs
3. **Add chart generation**: TradingView-style charts
4. **Implement caching**: Redis for report caching
5. **Add user authentication**: Multi-user support
6. **Enhance PDF**: Add charts and better formatting

## Support

For issues or questions, refer to:
- Architecture documentation: `ARCHITECTURE.md`
- API documentation: http://localhost:8000/docs
- Test files: `backend/tests/`

