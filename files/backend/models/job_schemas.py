"""
Job queue schemas for async report generation
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from enum import Enum


class JobStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ReportMode(str, Enum):
    DRAFT = "draft"
    PUBLISH = "publish"


class GenerateReportRequest(BaseModel):
    ticker: str = Field(..., description="Stock ticker symbol")
    company_name: Optional[str] = Field(None, description="Optional company name")
    mode: ReportMode = Field(ReportMode.DRAFT, description="Report mode: draft or publish")
    requester: Optional[str] = Field(None, description="User ID or identifier")
    force_regenerate: bool = Field(False, description="Force regeneration even if cached")


class JobResponse(BaseModel):
    job_id: str
    status: JobStatus
    ticker: str
    created_at: str
    estimated_completion: Optional[str] = None
    error: Optional[str] = None


class ReportResult(BaseModel):
    """Complete report result from job"""
    job_id: str
    ticker: str
    company_name: str
    status: JobStatus
    executive_summary: Dict[str, Any]
    full_report_json: Dict[str, Any]
    pdf_url: Optional[str] = None
    provenance_index: Dict[str, List[Dict[str, Any]]]  # Maps claim_id to evidence list
    generated_at: str
    processing_time_seconds: Optional[float] = None
    agent_logs: Optional[List[Dict[str, Any]]] = None
    validation_warnings: Optional[List[str]] = None

