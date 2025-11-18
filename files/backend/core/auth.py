from fastapi import Header, HTTPException
from core.config import settings

def get_api_key(x_api_key: str = Header(None)):
    if not x_api_key or x_api_key != "changeme":
        # swap to settings.API_KEY in real impl!
        raise HTTPException(status_code=401, detail="Bad or missing API key")
    return x_api_key