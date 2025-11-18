...
## Demo Script (Recommended Walkthrough)

```bash
# 1. Clone and setup
git clone <repo> && cd <repo>
cp .env.example .env

# 2. Start stack (needs Docker)
make dev

# 3. Ingest the seed PDF and pre-populate data
make ingest-sample

# 4. Fetch Research
#   - Go to http://localhost:3000/research
#   - Enter ticker: RIL (or AMZN for yfinance)
#   - See full analyst note, evidence, and provenance mapping

# 5. Admin pipeline
#   - Upload your own PDF from http://localhost:3000/admin

# 6. Run all tests (unit + e2e)
make test

# 7. Try Playwright e2e in another terminal:
cd tests && npx playwright test

# 8. See logs (backend prints structured logs, errors, and RAG evidence links)
```

> **You should see:**  
> - Upload triggers ingestion, pipeline logs to console  
> - Research viewer returns analyst note with at least 3 evidence lines mapping to PDF source/page  
> - Backtest returns results with total_return, drawdown, sharpe  
> - No frontend-bundled secrets (verified via build)  
> - All criteria in CHECKLIST.md checked

...