from fastapi import APIRouter
from api.ingest import router as ingest_router
from api.research import router as research_router
from api.report import router as report_router
from api.llm import router as llm_router
from api.backtest import router as backtest_router
from api.health import router as health_router
from api.admin import router as admin_router
from api.ohlc import router as ohlc_router
from api.sources import router as sources_router

api_router = APIRouter()
api_router.include_router(report_router, prefix="", tags=["report"])  # /api/generate-report, /api/report/{job_id}
api_router.include_router(ingest_router, prefix="/ingest", tags=["ingest"])
api_router.include_router(research_router, prefix="/research", tags=["research"])
api_router.include_router(ohlc_router, prefix="/ohlc", tags=["ohlc"])
api_router.include_router(sources_router, prefix="/sources", tags=["sources"])
api_router.include_router(llm_router, prefix="/llm", tags=["llm"])
api_router.include_router(backtest_router, prefix="/backtest", tags=["backtest"])
api_router.include_router(health_router, prefix="/health", tags=["health"])
api_router.include_router(admin_router, prefix="/admin", tags=["admin"])