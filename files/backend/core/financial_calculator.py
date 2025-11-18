"""
Financial Calculation Engine
Handles DCF, valuation metrics, financial ratios, and sensitivity analysis
"""
from typing import Dict, List, Optional
import pandas as pd
import numpy as np
from models.schemas import DCFInputs, DCFSensitivity, FinancialMetrics


class FinancialCalculator:
    """Financial calculation engine for equity research"""
    
    @staticmethod
    def calculate_dcf(inputs: DCFInputs) -> Dict[str, float]:
        """
        Calculate DCF valuation based on inputs.
        Returns fair value per share and intermediate calculations.
        """
        wacc = inputs.wacc
        terminal_growth = inputs.terminal_growth_rate
        forecast_years = inputs.forecast_years
        
        # Build cash flow projections
        cash_flows = []
        years = sorted([int(k) for k in inputs.revenue_projections.keys()])
        
        for year in years[:forecast_years]:
            year_str = str(year)
            revenue = inputs.revenue_projections.get(year_str, 0)
            margin = inputs.margin_projections.get(year_str, 0.15)  # Default 15% margin
            
            ebit = revenue * margin
            # Simplified: tax rate 25%, D&A as % of revenue, capex, NWC changes
            tax_rate = 0.25
            nopat = ebit * (1 - tax_rate)
            
            # Add back D&A (simplified as % of revenue)
            da_rate = 0.03
            da = revenue * da_rate
            ebitda_adj = nopat + da
            
            # Subtract capex
            capex = revenue * inputs.capex_as_pct_revenue
            # Subtract NWC changes
            nwc_change = revenue * inputs.nwc_as_pct_revenue if year == years[0] else 0
            
            fcf = ebitda_adj - capex - nwc_change
            cash_flows.append({
                'year': year,
                'revenue': revenue,
                'fcf': fcf
            })
        
        # Calculate present value of forecast period
        pv_forecast = sum(
            cf['fcf'] / ((1 + wacc) ** (i + 1))
            for i, cf in enumerate(cash_flows)
        )
        
        # Terminal value (perpetuity method)
        final_fcf = cash_flows[-1]['fcf']
        terminal_value = (final_fcf * (1 + terminal_growth)) / (wacc - terminal_growth)
        pv_terminal = terminal_value / ((1 + wacc) ** forecast_years)
        
        # Enterprise value
        enterprise_value = pv_forecast + pv_terminal
        
        # Assume net debt = 0 for simplicity (in real app, fetch from financials)
        equity_value = enterprise_value
        # Assume shares outstanding (in real app, fetch from company data)
        shares_outstanding = 1e9  # Placeholder
        fair_value_per_share = equity_value / shares_outstanding
        
        return {
            'fair_value_per_share': fair_value_per_share,
            'enterprise_value': enterprise_value,
            'equity_value': equity_value,
            'pv_forecast': pv_forecast,
            'pv_terminal': pv_terminal,
            'terminal_value': terminal_value
        }
    
    @staticmethod
    def calculate_dcf_sensitivity(inputs: DCFInputs) -> DCFSensitivity:
        """
        Calculate DCF sensitivity analysis for different WACC and growth scenarios.
        """
        base_case = FinancialCalculator.calculate_dcf(inputs)
        base_fv = base_case['fair_value_per_share']
        
        # WACC sensitivity (±2% in 0.5% increments)
        wacc_sensitivity = {}
        for wacc_delta in [-0.02, -0.015, -0.01, -0.005, 0, 0.005, 0.01, 0.015, 0.02]:
            new_inputs = DCFInputs(**inputs.dict())
            new_inputs.wacc = inputs.wacc + wacc_delta
            if new_inputs.wacc > new_inputs.terminal_growth_rate:  # Valid DCF condition
                result = FinancialCalculator.calculate_dcf(new_inputs)
                wacc_sensitivity[f"{new_inputs.wacc:.1%}"] = result['fair_value_per_share']
        
        # Growth sensitivity (±1% in 0.25% increments)
        growth_sensitivity = {}
        for growth_delta in [-0.01, -0.0075, -0.005, -0.0025, 0, 0.0025, 0.005, 0.0075, 0.01]:
            new_inputs = DCFInputs(**inputs.dict())
            new_inputs.terminal_growth_rate = inputs.terminal_growth_rate + growth_delta
            if new_inputs.wacc > new_inputs.terminal_growth_rate:
                result = FinancialCalculator.calculate_dcf(new_inputs)
                growth_sensitivity[f"{new_inputs.terminal_growth_rate:.2%}"] = result['fair_value_per_share']
        
        # Scenario analysis
        # Bull case: lower WACC, higher growth
        bull_inputs = DCFInputs(**inputs.dict())
        bull_inputs.wacc = inputs.wacc - 0.01
        bull_inputs.terminal_growth_rate = inputs.terminal_growth_rate + 0.005
        bull_result = FinancialCalculator.calculate_dcf(bull_inputs) if bull_inputs.wacc > bull_inputs.terminal_growth_rate else {'fair_value_per_share': base_fv * 1.2}
        
        # Bear case: higher WACC, lower growth
        bear_inputs = DCFInputs(**inputs.dict())
        bear_inputs.wacc = inputs.wacc + 0.01
        bear_inputs.terminal_growth_rate = inputs.terminal_growth_rate - 0.005
        bear_result = FinancialCalculator.calculate_dcf(bear_inputs) if bear_inputs.wacc > bear_inputs.terminal_growth_rate else {'fair_value_per_share': base_fv * 0.8}
        
        scenario_analysis = {
            'bull_case': bull_result['fair_value_per_share'],
            'base_case': base_fv,
            'bear_case': bear_result['fair_value_per_share']
        }
        
        return DCFSensitivity(
            base_case_fair_value=base_fv,
            wacc_sensitivity=wacc_sensitivity,
            growth_sensitivity=growth_sensitivity,
            scenario_analysis=scenario_analysis
        )
    
    @staticmethod
    def calculate_financial_metrics(
        income_statement: Dict,
        balance_sheet: Dict,
        cash_flow: Dict,
        market_data: Dict
    ) -> FinancialMetrics:
        """
        Calculate financial metrics and ratios from financial statements.
        """
        # Extract key metrics (simplified - in real app, parse from actual financial data)
        revenue_ttm = income_statement.get('revenue_ttm', 0)
        net_income_ttm = income_statement.get('net_income_ttm', 0)
        ebitda_ttm = income_statement.get('ebitda_ttm', 0)
        total_assets = balance_sheet.get('total_assets', 1)
        total_equity = balance_sheet.get('total_equity', 1)
        total_debt = balance_sheet.get('total_debt', 0)
        current_assets = balance_sheet.get('current_assets', 0)
        current_liabilities = balance_sheet.get('current_liabilities', 1)
        fcf_ttm = cash_flow.get('free_cash_flow_ttm', 0)
        
        market_cap = market_data.get('market_cap', 1)
        shares_outstanding = market_data.get('shares_outstanding', 1)
        price = market_data.get('price', 1)
        
        # Calculate ratios
        ebitda_margin = (ebitda_ttm / revenue_ttm * 100) if revenue_ttm > 0 else 0
        pe_ratio = (price / (net_income_ttm / shares_outstanding)) if net_income_ttm > 0 else None
        pb_ratio = (market_cap / total_equity) if total_equity > 0 else None
        ev = market_cap + total_debt
        ev_ebitda = (ev / ebitda_ttm) if ebitda_ttm > 0 else None
        roe = (net_income_ttm / total_equity * 100) if total_equity > 0 else None
        roa = (net_income_ttm / total_assets * 100) if total_assets > 0 else None
        debt_to_equity = (total_debt / total_equity) if total_equity > 0 else None
        current_ratio = (current_assets / current_liabilities) if current_liabilities > 0 else None
        fcf_yield = (fcf_ttm / market_cap * 100) if market_cap > 0 else None
        
        return FinancialMetrics(
            revenue_ttm=revenue_ttm,
            net_income_ttm=net_income_ttm,
            ebitda_ttm=ebitda_ttm,
            ebitda_margin=ebitda_margin,
            pe_ratio=pe_ratio,
            pb_ratio=pb_ratio,
            ev_ebitda=ev_ebitda,
            roe=roe,
            roa=roa,
            debt_to_equity=debt_to_equity,
            current_ratio=current_ratio,
            free_cash_flow_ttm=fcf_ttm,
            fcf_yield=fcf_yield
        )

