"""
Validator Agent: Validates schema, checks numerics, flags unverified claims
"""
from typing import Dict, List, Optional, Any
from pydantic import ValidationError
from models.schemas import FullReport, ExecutiveSummary
from models.job_schemas import ReportResult


class ValidatorAgent:
    """Validates report outputs and flags issues"""
    
    def __init__(self):
        self.warnings = []
        self.errors = []
    
    async def execute(self, report_data: Dict, agent_outputs: Dict,
                     data_store: Dict) -> Dict[str, Any]:
        """
        Validate report and check for issues.
        
        Returns:
            {
                "is_valid": bool,
                "warnings": List[str],
                "errors": List[str],
                "validation_details": Dict
            }
        """
        self.warnings = []
        self.errors = []
        
        # Schema validation
        schema_valid = self._validate_schema(report_data)
        
        # Numeric validation
        numeric_valid = self._validate_numerics(report_data, data_store)
        
        # Provenance validation
        provenance_valid = self._validate_provenance(report_data)
        
        # Cross-checks
        cross_check_valid = self._cross_check_claims(report_data, agent_outputs)
        
        is_valid = schema_valid and numeric_valid and provenance_valid and cross_check_valid
        
        return {
            "is_valid": is_valid,
            "warnings": self.warnings,
            "errors": self.errors,
            "validation_details": {
                "schema_valid": schema_valid,
                "numeric_valid": numeric_valid,
                "provenance_valid": provenance_valid,
                "cross_check_valid": cross_check_valid
            }
        }
    
    def _validate_schema(self, report_data: Dict) -> bool:
        """Validate report against Pydantic schema"""
        try:
            # Try to parse executive summary
            if "executive_summary" in report_data:
                ExecutiveSummary(**report_data["executive_summary"])
            
            # Try to parse full report if available
            if "full_report" in report_data:
                FullReport(**report_data["full_report"])
            
            return True
        except ValidationError as e:
            self.errors.append(f"Schema validation failed: {str(e)}")
            return False
        except Exception as e:
            self.errors.append(f"Unexpected validation error: {str(e)}")
            return False
    
    def _validate_numerics(self, report_data: Dict, data_store: Dict) -> bool:
        """Validate numeric claims against data store"""
        valid = True
        
        # Check executive summary numerics
        if "executive_summary" in report_data:
            exec_sum = report_data["executive_summary"]
            price_target = exec_sum.get("price_target")
            
            if price_target:
                # Check if price target is reasonable (within 3x current price)
                current_price = data_store.get("current_price", 0)
                if current_price > 0:
                    if price_target > current_price * 3 or price_target < current_price * 0.3:
                        self.warnings.append(
                            f"Price target {price_target} seems extreme relative to current price {current_price}"
                        )
        
        # Check for balance sheet identities
        # In production, would validate: Assets = Liabilities + Equity
        
        return valid
    
    def _validate_provenance(self, report_data: Dict) -> bool:
        """Validate that all numeric claims have provenance"""
        valid = True
        unverified_claims = []
        
        # Check executive summary
        if "executive_summary" in report_data:
            exec_sum = report_data["executive_summary"]
            citations = exec_sum.get("evidence_citations", [])
            
            # Check if key numerics have citations
            if exec_sum.get("price_target") and not citations:
                unverified_claims.append("Price target in executive summary")
        
        # Check report sections
        if "full_report_sections" in report_data:
            for section in report_data["full_report_sections"]:
                citations = section.get("evidence_citations", [])
                # In production, would extract numeric claims and verify citations
        
        if unverified_claims:
            self.warnings.extend([
                f"Unverified claim (marked for review): {claim}"
                for claim in unverified_claims
            ])
        
        return valid
    
    def _cross_check_claims(self, report_data: Dict, agent_outputs: Dict) -> bool:
        """Cross-check claims against agent outputs"""
        valid = True
        
        # Check if price target matches valuation agent output
        if "executive_summary" in report_data and "valuation" in agent_outputs:
            exec_target = report_data["executive_summary"].get("price_target")
            val_target = agent_outputs["valuation"].get("target_price")
            
            if exec_target and val_target:
                diff_pct = abs(exec_target - val_target) / val_target * 100
                if diff_pct > 10:  # More than 10% difference
                    self.warnings.append(
                        f"Price target mismatch: Executive summary {exec_target} vs Valuation {val_target}"
                    )
        
        return valid

