"""
Valuation Agent: Runs DCF analysis and peer comps
"""
from typing import Dict, List, Optional
from core.financial_calculator import FinancialCalculator
from models.schemas import DCFInputs, DCFSensitivity


class ValuationAgent:
    """Performs DCF valuation and comparable company analysis"""
    
    def __init__(self):
        self.financial_calc = FinancialCalculator()
    
    async def execute(self, ticker: str, dcf_inputs: Dict, 
                     market_data: Dict, fundamentals: Dict) -> Dict[str, Any]:
        """
        Execute valuation analysis.
        
        Returns:
            {
                "dcf_valuation": Dict,
                "dcf_sensitivity": Dict,
                "peer_comps": List[Dict],
                "target_price": float,
                "valuation_summary": Dict
            }
        """
        # Run DCF analysis
        dcf_inputs_obj = DCFInputs(**dcf_inputs)
        dcf_result = self.financial_calc.calculate_dcf(dcf_inputs_obj)
        
        # Run DCF sensitivity
        dcf_sensitivity = self.financial_calc.calculate_dcf_sensitivity(dcf_inputs_obj)
        
        # Peer comparable analysis (simplified)
        peer_comps = await self._analyze_peer_comps(ticker, market_data, fundamentals)
        
        # Determine target price
        target_price = self._determine_target_price(
            dcf_result, dcf_sensitivity, peer_comps, market_data
        )
        
        # Valuation summary
        valuation_summary = {
            "dcf_fair_value": dcf_result["fair_value_per_share"],
            "current_price": market_data.get("price", 0),
            "target_price": target_price,
            "upside_potential": ((target_price - market_data.get("price", 0)) / market_data.get("price", 1) * 100) if market_data.get("price", 0) > 0 else 0,
            "valuation_method": "DCF + Peer Comps"
        }
        
        return {
            "dcf_valuation": dcf_result,
            "dcf_sensitivity": dcf_sensitivity.dict(),
            "peer_comps": peer_comps,
            "target_price": target_price,
            "valuation_summary": valuation_summary
        }
    
    async def _analyze_peer_comps(self, ticker: str, market_data: Dict, 
                                  fundamentals: Dict) -> List[Dict]:
        """
        Analyze peer companies for comparable valuation.
        In production, would identify peers and fetch their data.
        """
        # Placeholder - in production:
        # 1. Identify peer companies (same sector/industry)
        # 2. Fetch their financial metrics
        # 3. Compute valuation multiples
        # 4. Apply to target company
        
        return []
    
    def _determine_target_price(self, dcf_result: Dict, dcf_sensitivity: Dict,
                               peer_comps: List[Dict], market_data: Dict) -> float:
        """Determine target price from multiple valuation methods"""
        # Primary: DCF base case
        dcf_fair_value = dcf_result.get("fair_value_per_share", 0)
        
        # If peer comps available, use average
        if peer_comps:
            comp_prices = [comp.get("implied_price", 0) for comp in peer_comps if comp.get("implied_price")]
            if comp_prices:
                avg_comp_price = sum(comp_prices) / len(comp_prices)
                # Weighted average: 70% DCF, 30% comps
                target = dcf_fair_value * 0.7 + avg_comp_price * 0.3
                return target
        
        # Fallback to DCF
        return dcf_fair_value

