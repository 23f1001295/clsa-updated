import pytest
from core.yfinance_adapter import YFinanceAdapter

@pytest.mark.skip(reason="Requires network and yfinance, run locally")
def test_fetch_ohlc():
    adapter = YFinanceAdapter()
    data = adapter.fetch_ohlc("AAPL", start="2020-01-01", end="2020-12-31")
    assert isinstance(data, dict)
    assert len(data) > 0
    assert "Open" in list(list(data.values())[0].keys())