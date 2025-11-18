# Integration Demo Guide

This guide walks through generating a research report for RIL (Reliance Industries Limited) using the equity research platform.

## Prerequisites

1. Docker and Docker Compose installed
2. `.env` file configured with LLM API keys (see `.env.example`)
3. At least one LLM provider API key set (OpenAI, Anthropic, or Google)

## Step 1: Start the Stack

```bash
# Start all services
docker-compose up --build -d

# Check service health
docker-compose ps

# View logs
docker-compose logs -f backend
```

Services should be available at:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- MinIO Console: http://localhost:9001 (minio/minio123)

## Step 2: Ingest Sample PDF (Optional)

If you have a CLSA PDF for RIL:

```bash
# Upload via admin endpoint
curl -X POST http://localhost:8000/api/ingest/pdf \
  -F "file=@/path/to/ril_report.pdf" \
  -F "ticker=RIL" \
  -H "x-api-key: your-admin-key"
```

Or use the admin UI at http://localhost:3000/admin

## Step 3: Generate Research Report

### Option A: Via Frontend UI

1. Navigate to http://localhost:3000
2. Enter ticker: `RIL`
3. Click "Generate Report"
4. Wait 30-60 seconds for report generation
5. View report with evidence and provenance
6. Download PDF

### Option B: Via API

```bash
# 1. Create report generation job
curl -X POST http://localhost:8000/api/generate-report \
  -H "Content-Type: application/json" \
  -d '{
    "ticker": "RIL",
    "company_name": "Reliance Industries Limited",
    "mode": "draft"
  }'

# Response:
# {
#   "job_id": "abc123...",
#   "status": "queued",
#   "ticker": "RIL",
#   "created_at": "2024-01-01T12:00:00"
# }

# 2. Poll for status (replace JOB_ID)
JOB_ID="abc123..."
curl http://localhost:8000/api/report/$JOB_ID

# Keep polling until status is "completed"
# When completed, response includes:
# - executive_summary
# - full_report_json
# - pdf_url
# - provenance_index
```

## Step 4: Verify Report Quality

### Check Executive Summary

The executive summary should contain:
- ✅ Investment rating (Buy/Hold/Sell)
- ✅ Price target (numeric)
- ✅ Entry zone (price range)
- ✅ Stop-loss level
- ✅ Confidence level
- ✅ Top 3 key drivers
- ✅ Top 3 key risks
- ✅ At least 3 evidence citations

### Check Full Report

The full report should include:
- ✅ Business Summary section
- ✅ Investment Thesis section
- ✅ Financial Summary with metrics
- ✅ DCF Valuation analysis
- ✅ Technical Analysis with indicators
- ✅ Trade Plan with entry/target/stop-loss
- ✅ Sentiment Analysis
- ✅ Evidence citations throughout

### Check Provenance

Every numeric claim should have:
- ✅ Source ID (e.g., filename)
- ✅ Page number
- ✅ Confidence score

## Step 5: Download PDF

```bash
# PDF URL is in the report result
# Download via:
curl http://localhost:8000/api/sources/pdf/{pdf_filename} -o report.pdf

# Or use the frontend download button
```

## Step 6: View Evidence

In the frontend:
1. Click on any numeric claim (highlighted)
2. Evidence popover shows:
   - Source file name
   - Page number
   - Excerpt from source
   - Confidence score

## Troubleshooting

### Report Generation Fails

1. Check backend logs:
   ```bash
   docker-compose logs backend
   ```

2. Verify LLM API keys are set:
   ```bash
   docker-compose exec backend env | grep API_KEY
   ```

3. Check job status:
   ```bash
   curl http://localhost:8000/api/report/{job_id}
   ```

### No Evidence in Report

1. Ensure PDFs are ingested:
   ```bash
   curl http://localhost:8000/api/admin/documents
   ```

2. Check vector DB has chunks:
   ```bash
   docker-compose exec backend python -c "from core.vector_adapter import VectorAdapter; v = VectorAdapter(); print(v.collection.count())"
   ```

### PDF Generation Fails

1. Check if reportlab is installed:
   ```bash
   docker-compose exec backend pip list | grep reportlab
   ```

2. Check PDF generator logs in backend output

## Expected Output

For RIL ticker, you should see:

1. **Executive Summary** (~400 words):
   - Rating: Buy/Hold/Sell
   - Price Target: ₹X,XXX
   - Entry Zone: ₹X,XXX - ₹X,XXX
   - Stop Loss: ₹X,XXX
   - Confidence: High/Medium/Low

2. **Full Report Sections**:
   - Business Summary
   - Investment Thesis
   - Key Drivers (with evidence)
   - Risks & Catalysts
   - Financial Summary
   - Valuation Analysis
   - Technical Analysis
   - Trade Plan

3. **Provenance Index**:
   - Maps each claim to source documents
   - Shows page numbers and confidence scores

4. **PDF Report**:
   - Professional layout
   - Cover page
   - Table of contents
   - All sections with charts
   - Evidence footnotes

## Next Steps

1. Review generated report
2. Check validation warnings (if any)
3. Verify all numeric claims have sources
4. Download PDF for distribution
5. Use report for investment decisions (with human analyst review)

## Performance Benchmarks

- Report generation: 30-60 seconds
- PDF generation: 5-10 seconds
- Total time: ~1-2 minutes

## Cost Estimates

Per report generation:
- LLM calls: ~$0.50-$2.00 (depending on provider)
- Embeddings: ~$0.01-$0.10
- Total: ~$0.51-$2.10 per report

Use rate limiting and caching to control costs in production.

