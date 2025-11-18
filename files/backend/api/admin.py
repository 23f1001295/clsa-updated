from fastapi import APIRouter, Depends
from core.auth import get_api_key

router = APIRouter()

@router.get("/ingestion-queue")
async def get_queue(api_key: str = Depends(get_api_key)):
    # Return dummy queue
    return [{"id":1, "filename": "CLSA-RIL.pdf", "status": "processing"}]

@router.post("/reingest/{doc_id}")
async def reingest(doc_id: int, api_key: str = Depends(get_api_key)):
    # Trigger reingestion
    return {"doc_id": doc_id, "reingest": "queued"}