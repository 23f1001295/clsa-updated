"""
Editor Agent: Synthesizes final report using Gemini 2.5 Pro for long-context assembly
"""
from typing import Dict, List, Optional, Any
from core.llm_adapter import get_llm_provider, LLMProvider
from models.schemas import ExecutiveSummary, FullReportSection, EvidenceEntry
import json


class EditorAgent:
    """Synthesizes final research report with line-level provenance"""
    
    def __init__(self, llm_provider: Optional[str] = None):
        # Use Gemini for long-context synthesis
        self.llm = get_llm_provider(llm_provider or "gemini")
        self.provenance_map = {}  # Maps claim_id to evidence
    
    async def execute(self, ticker: str, company_name: str,
                     agent_outputs: Dict[str, Any],
                     evidence_chunks: List[Dict]) -> Dict[str, Any]:
        """
        Synthesize final report from all agent outputs.
        
        Returns:
            {
                "executive_summary": Dict,
                "full_report_sections": List[Dict],
                "provenance_index": Dict
            }
        """
        # Build context from agent outputs
        context = self._build_context(agent_outputs, evidence_chunks)
        
        # Generate executive summary
        exec_summary = await self._generate_executive_summary(
            ticker, company_name, context
        )
        
        # Generate full report sections
        report_sections = await self._generate_report_sections(
            ticker, company_name, context, evidence_chunks
        )
        
        return {
            "executive_summary": exec_summary,
            "full_report_sections": report_sections,
            "provenance_index": self.provenance_map
        }
    
    def _build_context(self, agent_outputs: Dict, evidence_chunks: List[Dict]) -> str:
        """Build context string from agent outputs"""
        context_parts = []
        
        # Data Engineer output
        if "data_engineer" in agent_outputs:
            de = agent_outputs["data_engineer"]
            context_parts.append(f"Market Data: {json.dumps(de.get('fundamentals', {}), indent=2)}")
        
        # Quant output
        if "quant" in agent_outputs:
            quant = agent_outputs["quant"]
            context_parts.append(f"Technical Analysis: {json.dumps(quant.get('technical_indicators', {}), indent=2)}")
        
        # Fundamentals output
        if "fundamentals" in agent_outputs:
            fund = agent_outputs["fundamentals"]
            context_parts.append(f"Financial Analysis: {json.dumps(fund.get('financial_summary', {}), indent=2)}")
        
        # Valuation output
        if "valuation" in agent_outputs:
            val = agent_outputs["valuation"]
            context_parts.append(f"Valuation: {json.dumps(val.get('dcf_valuation', {}), indent=2)}")
        
        # Sentiment output
        if "sentiment" in agent_outputs:
            sent = agent_outputs["sentiment"]
            context_parts.append(f"Sentiment: {json.dumps(sent, indent=2)}")
        
        # Evidence
        if evidence_chunks:
            evidence_text = "\n".join([
                f"[{chunk.get('source_id', 'Unknown')}, p{chunk.get('page', 0)}]: {chunk.get('text', '')[:200]}"
                for chunk in evidence_chunks[:20]
            ])
            context_parts.append(f"Evidence from Documents:\n{evidence_text}")
        
        return "\n\n".join(context_parts)
    
    async def _generate_executive_summary(self, ticker: str, company_name: str,
                                         context: str) -> Dict:
        """Generate executive summary with provenance"""
        prompt = f"""
        Generate an executive summary for {company_name} ({ticker}) equity research report.
        
        Requirements:
        - 300-600 words
        - Include investment rating (Buy/Hold/Sell)
        - Include price target
        - Include entry zone (best price range to enter)
        - Include stop-loss level
        - Include confidence level (high/medium/low)
        - List top 3 catalysts/drivers
        - List top 3 risks
        - Every numeric claim must cite source in format: [source_id, page]
        
        Context:
        {context}
        
        Output as JSON with fields:
        {{
            "investment_thesis_summary": str,
            "rating": str,
            "price_target": float,
            "entry_range": {{"min": float, "max": float}},
            "stop_loss": float,
            "confidence": str,
            "key_drivers": [str, str, str],
            "key_risks": [str, str, str],
            "recommendation": str,
            "evidence_citations": [{{"claim": str, "source_id": str, "page": int}}]
        }}
        """
        
        system_prompt = """You are a senior equity research analyst. Write professional, 
        data-driven executive summaries. Always cite sources for numeric claims."""
        
        try:
            result = await self.llm.generate_json(prompt, system_prompt=system_prompt)
            
            # Build provenance index
            if "evidence_citations" in result:
                for citation in result["evidence_citations"]:
                    claim_id = f"exec_summary_{hash(citation['claim'])}"
                    self.provenance_map[claim_id] = {
                        "claim": citation["claim"],
                        "source_id": citation["source_id"],
                        "page": citation["page"]
                    }
            
            return result
        except Exception as e:
            print(f"Error generating executive summary: {e}")
            return {
                "investment_thesis_summary": f"{company_name} analysis based on available data.",
                "rating": "Hold",
                "price_target": 0.0,
                "entry_range": {"min": 0.0, "max": 0.0},
                "stop_loss": 0.0,
                "confidence": "medium",
                "key_drivers": [],
                "key_risks": [],
                "recommendation": "Further analysis required."
            }
    
    async def _generate_report_sections(self, ticker: str, company_name: str,
                                       context: str, evidence_chunks: List[Dict]) -> List[Dict]:
        """Generate full report sections"""
        sections = [
            "Business Summary",
            "Investment Thesis",
            "Key Drivers",
            "Risks & Catalysts",
            "Financial Summary",
            "Earnings & Guidance",
            "Valuation Analysis",
            "Comparable Company Analysis",
            "Technical Analysis",
            "Sentiment & Analyst Consensus",
            "Trade Plan"
        ]
        
        report_sections = []
        
        for section_title in sections:
            section_prompt = f"""
            Write the "{section_title}" section for {company_name} ({ticker}) research report.
            
            Requirements:
            - Comprehensive analysis (500-1000 words)
            - Cite sources for all numeric claims: [source_id, page]
            - Use evidence from provided context
            
            Context:
            {context}
            
            Output as JSON:
            {{
                "title": "{section_title}",
                "content": str,
                "evidence_citations": [{{"claim": str, "source_id": str, "page": int}}]
            }}
            """
            
            try:
                result = await self.llm.generate_json(section_prompt)
                
                # Build provenance
                if "evidence_citations" in result:
                    for citation in result["evidence_citations"]:
                        claim_id = f"{section_title}_{hash(citation['claim'])}"
                        self.provenance_map[claim_id] = {
                            "claim": citation["claim"],
                            "source_id": citation["source_id"],
                            "page": citation["page"]
                        }
                
                report_sections.append(result)
            except Exception as e:
                print(f"Error generating section {section_title}: {e}")
                report_sections.append({
                    "title": section_title,
                    "content": f"Analysis for {section_title} section.",
                    "evidence_citations": []
                })
        
        return report_sections

