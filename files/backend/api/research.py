from fastapi import APIRouter, Path, HTTPException, Query
from fastapi.responses import Response
from core.multi_agent_orchestrator import MultiAgentOrchestrator
from core.pdf_generator import PDFGenerator
from models.schemas import ResearchReportResponse, EvidenceEntry
from datetime import datetime
import time
import os

router = APIRouter()

# Initialize orchestrator (singleton pattern - in production, use dependency injection)
_orchestrator = None

def get_orchestrator() -> MultiAgentOrchestrator:
    """Get or create orchestrator instance"""
    global _orchestrator
    if _orchestrator is None:
        llm_provider = os.getenv("LLM_PROVIDER", "openai")
        _orchestrator = MultiAgentOrchestrator(llm_provider=llm_provider)
    return _orchestrator

@router.get("/{ticker}", response_model=ResearchReportResponse)
async def get_research(
    ticker: str = Path(..., description="Stock ticker symbol"),
    company_name: str = Query(None, description="Optional company name"),
    generate_pdf: bool = Query(False, description="Generate PDF version")
):
    """
    Generate comprehensive equity research report for a ticker.
    Orchestrates multiple AI agents to produce CLSA/Morgan-Stanley-grade research.
    """
    start_time = time.time()
    
    try:
        orchestrator = get_orchestrator()
        
        # Generate full report using multi-agent orchestration
        report = await orchestrator.generate_full_report(ticker, company_name)
        
        # Collect all evidence from report sections
        all_evidence = []
        for section in report.sections:
            all_evidence.extend(section.evidence)
        # Remove duplicates
        seen = set()
        unique_evidence = []
        for ev in all_evidence:
            key = (ev.source_file, ev.page, ev.text[:50])
            if key not in seen:
                seen.add(key)
                unique_evidence.append(ev)
        
        processing_time = time.time() - start_time
        
        response = ResearchReportResponse(
            report=report,
            evidence=unique_evidence,
            generated_at=datetime.utcnow().isoformat(),
            processing_time_seconds=processing_time
        )
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating research report: {str(e)}")

@router.get("/{ticker}/pdf")
async def get_research_pdf(ticker: str = Path(...)):
    """
    Generate and download PDF version of research report.
    """
    try:
        orchestrator = get_orchestrator()
        report = await orchestrator.generate_full_report(ticker)
        
        pdf_generator = PDFGenerator()
        pdf_bytes = pdf_generator.generate_pdf(report)
        
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename="research_report_{ticker}_{datetime.utcnow().strftime("%Y%m%d")}.pdf"'
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating PDF: {str(e)}")