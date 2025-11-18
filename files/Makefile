.PHONY: dev test clean ingest-sample generate-report help

help:
	@echo "Available commands:"
	@echo "  make dev              - Start all services with docker-compose"
	@echo "  make test             - Run all tests (unit + e2e)"
	@echo "  make clean            - Stop and remove all containers and volumes"
	@echo "  make ingest-sample     - Ingest sample PDF for testing"
	@echo "  make generate-report  - Generate report for RIL ticker"
	@echo "  make logs             - View backend logs"
	@echo "  make shell-backend    - Open shell in backend container"
	@echo "  make shell-frontend    - Open shell in frontend container"

dev:
	docker-compose up --build -d
	@echo "Services starting..."
	@echo "Frontend: http://localhost:3000"
	@echo "Backend API: http://localhost:8000"
	@echo "API Docs: http://localhost:8000/docs"
	@echo "MinIO Console: http://localhost:9001 (minio/minio123)"

test:
	docker-compose exec backend pytest backend/tests/ -v
	cd tests && npx playwright test

clean:
	docker-compose down -v
	docker system prune -f

ingest-sample:
	@echo "Ingesting sample PDF..."
	@if [ -f "sample_data/ril_report.pdf" ]; then \
		curl -X POST http://localhost:8000/api/ingest/pdf \
			-F "file=@sample_data/ril_report.pdf" \
			-F "ticker=RIL" \
			-H "x-api-key: ${ADMIN_API_KEY:-admin-key}"; \
	else \
		echo "Sample PDF not found at sample_data/ril_report.pdf"; \
		echo "Please provide a PDF file to ingest."; \
	fi

generate-report:
	@echo "Generating report for RIL..."
	@JOB_ID=$$(curl -s -X POST http://localhost:8000/api/generate-report \
		-H "Content-Type: application/json" \
		-d '{"ticker": "RIL", "mode": "draft"}' | jq -r '.job_id'); \
	echo "Job ID: $$JOB_ID"; \
	echo "Polling for status..."; \
	while true; do \
		STATUS=$$(curl -s http://localhost:8000/api/report/$$JOB_ID | jq -r '.status'); \
		echo "Status: $$STATUS"; \
		if [ "$$STATUS" = "completed" ]; then \
			echo "Report completed!"; \
			curl -s http://localhost:8000/api/report/$$JOB_ID | jq '.'; \
			break; \
		elif [ "$$STATUS" = "failed" ]; then \
			echo "Report generation failed!"; \
			curl -s http://localhost:8000/api/report/$$JOB_ID | jq '.error'; \
			break; \
		fi; \
		sleep 5; \
	done

logs:
	docker-compose logs -f backend

shell-backend:
	docker-compose exec backend /bin/bash

shell-frontend:
	docker-compose exec frontend /bin/sh

install-deps:
	pip install -r backend/requirements.txt
	cd frontend && npm install

setup:
	@echo "Setting up development environment..."
	cp .env.example .env
	@echo "Please edit .env and add your API keys"
	make install-deps
