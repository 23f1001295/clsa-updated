"""
Async job queue system using Redis
"""
import json
import uuid
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import redis
from core.config import settings
from models.job_schemas import JobStatus, JobResponse, ReportResult
import asyncio


class JobQueue:
    """Redis-based job queue for async report generation"""
    
    def __init__(self):
        self.redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
        self.job_prefix = "job:"
        self.queue_name = "report_queue"
    
    def create_job(self, ticker: str, company_name: Optional[str] = None, 
                   mode: str = "draft", requester: Optional[str] = None) -> str:
        """Create a new job and return job_id"""
        job_id = str(uuid.uuid4())
        job_data = {
            "job_id": job_id,
            "ticker": ticker,
            "company_name": company_name,
            "mode": mode,
            "requester": requester,
            "status": JobStatus.QUEUED.value,
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }
        
        # Store job metadata
        self.redis_client.setex(
            f"{self.job_prefix}{job_id}",
            3600 * 24,  # 24 hour TTL
            json.dumps(job_data)
        )
        
        # Add to queue
        self.redis_client.lpush(self.queue_name, job_id)
        
        return job_id
    
    def get_job_status(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Get job status and metadata"""
        job_data = self.redis_client.get(f"{self.job_prefix}{job_id}")
        if not job_data:
            return None
        
        return json.loads(job_data)
    
    def update_job_status(self, job_id: str, status: JobStatus, 
                         result: Optional[Dict[str, Any]] = None,
                         error: Optional[str] = None,
                         progress: Optional[float] = None):
        """Update job status"""
        job_data = self.get_job_status(job_id)
        if not job_data:
            return
        
        job_data["status"] = status.value
        job_data["updated_at"] = datetime.utcnow().isoformat()
        
        if result:
            job_data["result"] = result
        if error:
            job_data["error"] = error
        if progress is not None:
            job_data["progress"] = progress
        
        self.redis_client.setex(
            f"{self.job_prefix}{job_id}",
            3600 * 24,
            json.dumps(job_data)
        )
    
    def get_next_job(self) -> Optional[str]:
        """Get next job from queue (blocking)"""
        result = self.redis_client.brpop(self.queue_name, timeout=1)
        if result:
            return result[1]  # Return job_id
        return None
    
    def get_job_result(self, job_id: str) -> Optional[ReportResult]:
        """Get completed job result"""
        job_data = self.get_job_status(job_id)
        if not job_data or job_data.get("status") != JobStatus.COMPLETED.value:
            return None
        
        result_data = job_data.get("result")
        if not result_data:
            return None
        
        return ReportResult(**result_data)
    
    def cancel_job(self, job_id: str) -> bool:
        """Cancel a queued job"""
        job_data = self.get_job_status(job_id)
        if not job_data:
            return False
        
        if job_data["status"] in [JobStatus.COMPLETED.value, JobStatus.FAILED.value]:
            return False
        
        self.update_job_status(job_id, JobStatus.CANCELLED)
        # Remove from queue if still there
        self.redis_client.lrem(self.queue_name, 0, job_id)
        return True

