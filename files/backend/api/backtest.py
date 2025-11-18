from fastapi import APIRouter, Body

router = APIRouter()

class BacktestRequest(BaseModel):
    ticker: str
    strategy: str
    start: str = None
    end: str = None

@router.post("/")
async def run_backtest(req: BacktestRequest):
    """
    Run sandboxed backtest on historical OHLC and rules.
    """
    # TODO: implement backtest logic
    return {"results": {}, "metrics": {}}