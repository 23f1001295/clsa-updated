"""
Source retrieval API endpoints
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse, Response
import os

router = APIRouter()


@router.get("/{source_id}")
async def get_source(source_id: str):
    """
    Retrieve source document (PDF or parsed tables).
    In production, fetch from S3/MinIO.
    """
    # Placeholder - in production, fetch from object store
    # For now, return 404
    raise HTTPException(status_code=404, detail="Source not found. In production, fetch from S3/MinIO.")


@router.get("/pdf/{filename}")
async def get_pdf(filename: str):
    """
    Retrieve PDF file.
    In production, fetch from S3/MinIO.
    """
    # Placeholder
    raise HTTPException(status_code=404, detail="PDF not found. In production, fetch from S3/MinIO.")

