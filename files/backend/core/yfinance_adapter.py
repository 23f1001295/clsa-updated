import yfinance as yf
import pandas as pd
from typing import Dict, Optional, List
from datetime import datetime, timedelta

class YFinanceAdapter:
    """Enhanced yfinance adapter for comprehensive market data fetching"""
    
    def __init__(self, cache=None):
        self.cache = cache

    def fetch_ohlc(self, ticker: str, start: Optional[str] = None, end: Optional[str] = None, period: str = "1y") -> pd.DataFrame:
        """Fetch OHLC data"""
        try:
            stock = yf.Ticker(ticker)
            if start and end:
                data = stock.history(start=start, end=end)
            else:
                data = stock.history(period=period)
            return data
        except Exception as e:
            return pd.DataFrame()

    def fetch_earnings(self, ticker: str) -> Dict:
        """Fetch earnings data"""
        try:
            stock = yf.Ticker(ticker)
            earnings = stock.earnings
            return earnings.to_dict() if not earnings.empty else {}
        except Exception:
            return {}

    def fetch_financials(self, ticker: str) -> Dict:
        """Fetch financial statements"""
        try:
            stock = yf.Ticker(ticker)
            return {
                "income_statement": stock.financials.to_dict() if not stock.financials.empty else {},
                "balance_sheet": stock.balance_sheet.to_dict() if not stock.balance_sheet.empty else {},
                "cashflow": stock.cashflow.to_dict() if not stock.cashflow.empty else {}
            }
        except Exception:
            return {}

    def fetch_info(self, ticker: str) -> Dict:
        """Fetch company info and key metrics"""
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            return {
                "company_name": info.get("longName", ticker),
                "sector": info.get("sector", ""),
                "industry": info.get("industry", ""),
                "market_cap": info.get("marketCap", 0),
                "current_price": info.get("currentPrice", info.get("regularMarketPrice", 0)),
                "pe_ratio": info.get("trailingPE", None),
                "pb_ratio": info.get("priceToBook", None),
                "dividend_yield": info.get("dividendYield", None),
                "beta": info.get("beta", None),
                "52_week_high": info.get("fiftyTwoWeekHigh", None),
                "52_week_low": info.get("fiftyTwoWeekLow", None),
                "target_price": info.get("targetMeanPrice", None),
                "recommendation": info.get("recommendationKey", None)
            }
        except Exception:
            return {}

    def fetch_holders(self, ticker: str) -> Dict:
        """Fetch major holders"""
        try:
            stock = yf.Ticker(ticker)
            return {
                "institutional_holders": stock.institutional_holders.to_dict() if stock.institutional_holders is not None and not stock.institutional_holders.empty else {},
                "major_holders": stock.major_holders.to_dict() if stock.major_holders is not None and not stock.major_holders.empty else {}
            }
        except Exception:
            return {}

    def fetch_actions(self, ticker: str) -> Dict:
        """Fetch dividends and splits"""
        try:
            stock = yf.Ticker(ticker)
            actions = stock.actions
            return {
                "dividends": actions[actions["Dividends"] > 0].to_dict() if not actions.empty else {},
                "splits": actions[actions["Stock Splits"] > 0].to_dict() if not actions.empty else {}
            }
        except Exception:
            return {}

    def fetch_recommendations(self, ticker: str) -> List[Dict]:
        """Fetch analyst recommendations"""
        try:
            stock = yf.Ticker(ticker)
            recommendations = stock.recommendations
            if recommendations is not None and not recommendations.empty:
                return recommendations.tail(10).to_dict(orient="records")
            return []
        except Exception:
            return []