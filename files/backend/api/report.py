"""
Report generation API endpoints
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from models.job_schemas import GenerateReportRequest, JobResponse, ReportResult, JobStatus
from core.job_queue import JobQueue
from tasks.report_generation import ReportGenerationTask
import asyncio

router = APIRouter()
job_queue = JobQueue()
report_task = ReportGenerationTask()


@router.post("/generate-report", response_model=JobResponse)
async def generate_report(request: GenerateReportRequest, background_tasks: BackgroundTasks):
    """
    Queue a report generation job.
    Returns job_id for status polling.
    """
    try:
        job_id = job_queue.create_job(
            ticker=request.ticker,
            company_name=request.company_name,
            mode=request.mode.value,
            requester=request.requester
        )
        
        # Start background task
        background_tasks.add_task(
            report_task.execute,
            job_id=job_id,
            ticker=request.ticker,
            company_name=request.company_name,
            mode=request.mode.value
        )
        
        job_data = job_queue.get_job_status(job_id)
        return JobResponse(
            job_id=job_id,
            status=JobStatus(job_data["status"]),
            ticker=request.ticker,
            created_at=job_data["created_at"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create job: {str(e)}")


@router.get("/report/{job_id}", response_model=ReportResult)
async def get_report(job_id: str):
    """
    Get report status and result.
    Poll this endpoint until status is 'completed' or 'failed'.
    """
    job_data = job_queue.get_job_status(job_id)
    
    if not job_data:
        raise HTTPException(status_code=404, detail="Job not found")
    
    status = JobStatus(job_data["status"])
    
    if status == JobStatus.COMPLETED:
        result = job_queue.get_job_result(job_id)
        if result:
            return result
        else:
            raise HTTPException(status_code=500, detail="Job completed but result not found")
    
    elif status == JobStatus.FAILED:
        error = job_data.get("error", "Unknown error")
        raise HTTPException(status_code=500, detail=f"Job failed: {error}")
    
    else:
        # Job still running or queued
        return ReportResult(
            job_id=job_id,
            ticker=job_data["ticker"],
            company_name=job_data.get("company_name", ""),
            status=status,
            executive_summary={},
            full_report_json={},
            pdf_url=None,
            provenance_index={},
            generated_at=job_data.get("created_at", ""),
            processing_time_seconds=None
        )

