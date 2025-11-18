from fastapi import APIRouter, File, UploadFile, Depends, Form
from core.auth import get_api_key

router = APIRouter()

@router.post("/")
async def ingest_pdf(
    file: UploadFile = File(...),
    ticker: str = Form(None),
    api_key: str = Depends(get_api_key)
):
    # Pipeline: store to object, begin processing
    return {"status": "queued", "filename": file.filename, "ticker": ticker}