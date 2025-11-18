from pydantic import ValidationError
from typing import Optional, Dict, Any
from core.llm_adapter import LLMProvider, get_llm_provider

class LLMOrchestrator:
    """Legacy LLM orchestrator - kept for backward compatibility"""
    def __init__(self, llm_provider: Optional[LLMProvider] = None, prompt_templates: Optional[dict] = None, pydantic_schema=None):
        if llm_provider is None:
            self.llm = get_llm_provider()
        else:
            self.llm = llm_provider
        self.templates = prompt_templates or {}
        self.schema = pydantic_schema

    async def call(self, template_name: str, context_inputs: Dict[str, Any]):
        prompt = self.templates[template_name].format(**context_inputs)
        # Async call to LLM (must be server-side)
        response = await self.llm.generate(prompt)
        if self.schema:
            try:
                validated = self.schema.parse_obj(response)
                return validated.dict()
            except ValidationError as e:
                # Re-prompt with stricter instruction!
                context_inputs["_strict"] = True
                prompt2 = self.templates[template_name] + "\n[OUTPUT STRICTLY VALID JSON!]" 
                response2 = await self.llm.generate(prompt2)
                try:
                    validated2 = self.schema.parse_obj(response2)
                    return validated2.dict()
                except Exception as e2:
                    return {"error": "LLM response did not match schema", "error_detail": str(e2)}
        return {"response": response}