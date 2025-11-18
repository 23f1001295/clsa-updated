"""
OHLC data API endpoint
"""
from fastapi import APIRouter, Query, HTTPException
from core.yfinance_adapter import YFinanceAdapter
from datetime import datetime, timedelta
import pandas as pd

router = APIRouter()
yfinance = YFinanceAdapter()


@router.get("/{ticker}")
async def get_ohlc(
    ticker: str,
    start: str = Query(None, description="Start date (YYYY-MM-DD)"),
    end: str = Query(None, description="End date (YYYY-MM-DD)"),
    interval: str = Query("1d", description="Interval: 1d, 1wk, 1mo")
):
    """
    Get OHLC data for ticker.
    Falls back to yfinance if not in TimescaleDB.
    """
    try:
        # In production, query from TimescaleDB first
        # For now, use yfinance directly
        if start and end:
            data = yfinance.fetch_ohlc(ticker, start=start, end=end)
        else:
            # Default to 1 year
            end_date = datetime.now()
            start_date = end_date - timedelta(days=365)
            data = yfinance.fetch_ohlc(ticker, start=start_date.strftime("%Y-%m-%d"), 
                                      end=end_date.strftime("%Y-%m-%d"))
        
        if isinstance(data, pd.DataFrame) and not data.empty:
            return {
                "ticker": ticker,
                "data": data.to_dict(orient="index"),
                "start": start or (datetime.now() - timedelta(days=365)).strftime("%Y-%m-%d"),
                "end": end or datetime.now().strftime("%Y-%m-%d"),
                "interval": interval,
                "count": len(data)
            }
        else:
            raise HTTPException(status_code=404, detail="No OHLC data available")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching OHLC: {str(e)}")

