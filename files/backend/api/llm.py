from fastapi import APIRouter, Body, Depends
from pydantic import BaseModel, ValidationError
from core.auth import get_api_key
from core.llm_orchestrator import LLMOrchestrator

router = APIRouter()

class LLMAnalyzeRequest(BaseModel):
    template_name: str
    inputs: dict

# In real: Inject from DI/config
llm = LLMOrchestrator(
    llm_provider=None,
    prompt_templates={"summarize_document": "...", "generate_analyst_note": "..."},
    pydantic_schema=None
)

@router.post("/analyze")
async def analyze_with_llm(req: LLMAnalyzeRequest, api_key: str = Depends(get_api_key)):
    """
    Server-side LLM call with template/schema enforcement, logs request/response
    """
    try:
        result = await llm.call(req.template_name, req.inputs)
        return {"result": result}
    except ValidationError as e:
        return {"error": "Invalid schema", "details": str(e)}