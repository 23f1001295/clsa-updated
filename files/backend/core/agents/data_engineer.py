"""
Data Engineer Agent: Fetches OHLC, fundamentals, earnings, computes derived metrics
"""
from typing import Dict, List, Optional, Any
from core.yfinance_adapter import YFinanceAdapter
import pandas as pd
from datetime import datetime, timedelta


class DataEngineerAgent:
    """Fetches and processes market data and fundamentals"""
    
    def __init__(self):
        self.yfinance = YFinanceAdapter()
    
    async def execute(self, ticker: str) -> Dict[str, Any]:
        """
        Execute data engineering tasks.
        
        Returns:
            {
                "ohlc_data": Dict,
                "fundamentals": Dict,
                "earnings": Dict,
                "derived_metrics": Dict,
                "comp_tables": List[Dict]
            }
        """
        # Fetch OHLC data
        ohlc_data = await self._fetch_ohlc(ticker)
        
        # Fetch fundamentals
        fundamentals = await self._fetch_fundamentals(ticker)
        
        # Fetch earnings
        earnings = await self._fetch_earnings(ticker)
        
        # Compute derived metrics
        derived_metrics = self._compute_derived_metrics(ohlc_data, fundamentals)
        
        # Build comparable company tables (simplified)
        comp_tables = await self._build_comp_tables(ticker, fundamentals)
        
        return {
            "ohlc_data": ohlc_data,
            "fundamentals": fundamentals,
            "earnings": earnings,
            "derived_metrics": derived_metrics,
            "comp_tables": comp_tables,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    async def _fetch_ohlc(self, ticker: str) -> Dict:
        """Fetch OHLC data"""
        try:
            data = self.yfinance.fetch_ohlc(ticker, period="1y")
            if isinstance(data, pd.DataFrame) and not data.empty:
                return {
                    "data": data.to_dict(orient="index"),
                    "latest_price": float(data["Close"].iloc[-1]),
                    "period": "1y",
                    "total_days": len(data)
                }
        except Exception as e:
            print(f"Error fetching OHLC: {e}")
        return {}
    
    async def _fetch_fundamentals(self, ticker: str) -> Dict:
        """Fetch fundamental data"""
        try:
            info = self.yfinance.fetch_info(ticker)
            financials = self.yfinance.fetch_financials(ticker)
            
            return {
                "company_info": info,
                "financial_statements": financials
            }
        except Exception as e:
            print(f"Error fetching fundamentals: {e}")
        return {}
    
    async def _fetch_earnings(self, ticker: str) -> Dict:
        """Fetch earnings data"""
        try:
            earnings = self.yfinance.fetch_earnings(ticker)
            recommendations = self.yfinance.fetch_recommendations(ticker)
            
            return {
                "earnings_history": earnings,
                "analyst_recommendations": recommendations
            }
        except Exception as e:
            print(f"Error fetching earnings: {e}")
        return {}
    
    def _compute_derived_metrics(self, ohlc_data: Dict, fundamentals: Dict) -> Dict:
        """Compute derived financial metrics"""
        metrics = {}
        
        # From OHLC
        if ohlc_data.get("data"):
            data = pd.DataFrame(ohlc_data["data"]).T
            if not data.empty and "Close" in data.columns:
                close_prices = data["Close"]
                metrics["price_52w_high"] = float(close_prices.max())
                metrics["price_52w_low"] = float(close_prices.min())
                metrics["volatility_30d"] = float(close_prices.tail(30).pct_change().std() * (252 ** 0.5) * 100) if len(close_prices) >= 30 else None
        
        # From fundamentals
        financials = fundamentals.get("financial_statements", {})
        income = financials.get("income_statement", {})
        balance = financials.get("balance_sheet", {})
        cashflow = financials.get("cashflow", {})
        
        # Revenue growth (YoY)
        if income:
            # Simplified - in production, parse actual financial statements
            metrics["revenue_growth_yoy"] = None  # Would calculate from actual data
        
        # Margin calculations
        info = fundamentals.get("company_info", {})
        if info.get("marketCap") and income:
            metrics["market_cap"] = info["marketCap"]
        
        return metrics
    
    async def _build_comp_tables(self, ticker: str, fundamentals: Dict) -> List[Dict]:
        """
        Build comparable company analysis tables.
        In production, would fetch peer companies and compare metrics.
        """
        # Placeholder - in production, identify peers and fetch their data
        return []

