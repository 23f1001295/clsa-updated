"""
Quant Agent: Technical analysis, indicators, strategy testing
"""
from typing import Dict, List, Optional
from core.technical_analyzer import TechnicalAnalyzer
import pandas as pd


class QuantAgent:
    """Performs quantitative and technical analysis"""
    
    def __init__(self):
        self.technical_analyzer = TechnicalAnalyzer()
    
    async def execute(self, ticker: str, ohlc_data: Dict) -> Dict[str, Any]:
        """
        Execute quantitative analysis.
        
        Returns:
            {
                "technical_indicators": Dict,
                "trend_analysis": Dict,
                "strategy_signals": List[Dict],
                "entry_zones": List[Dict],
                "support_resistance": Dict
            }
        """
        # Convert OHLC data to DataFrame
        df = self._prepare_dataframe(ohlc_data)
        
        if df.empty:
            return {"error": "No OHLC data available"}
        
        # Calculate technical indicators
        indicators = self.technical_analyzer.calculate_indicators(df)
        
        # Trend analysis
        trend = self._analyze_trend(indicators, df)
        
        # Strategy signals (e.g., MA crossover)
        signals = self._generate_signals(df, indicators)
        
        # Entry zones
        entry_zones = self._identify_entry_zones(indicators, df)
        
        # Support/Resistance
        sr = {
            "support": indicators.support_level,
            "resistance": indicators.resistance_level
        }
        
        return {
            "technical_indicators": indicators.dict(),
            "trend_analysis": trend,
            "strategy_signals": signals,
            "entry_zones": entry_zones,
            "support_resistance": sr,
            "timestamp": pd.Timestamp.now().isoformat()
        }
    
    def _prepare_dataframe(self, ohlc_data: Dict) -> pd.DataFrame:
        """Convert OHLC dict to DataFrame"""
        if not ohlc_data.get("data"):
            return pd.DataFrame()
        
        try:
            data = ohlc_data["data"]
            df = pd.DataFrame(data).T
            
            # Ensure required columns exist
            required_cols = ["Open", "High", "Low", "Close", "Volume"]
            if all(col in df.columns for col in required_cols):
                return df
        except Exception as e:
            print(f"Error preparing DataFrame: {e}")
        
        return pd.DataFrame()
    
    def _analyze_trend(self, indicators, df: pd.DataFrame) -> Dict:
        """Analyze price trend"""
        trend = {
            "direction": "neutral",
            "strength": "weak",
            "timeframe": "short-term"
        }
        
        if indicators.sma_20 and indicators.sma_50 and indicators.current_price:
            if indicators.sma_20 > indicators.sma_50:
                trend["direction"] = "bullish"
            elif indicators.sma_20 < indicators.sma_50:
                trend["direction"] = "bearish"
            
            # Strength based on distance
            if indicators.sma_20:
                distance = abs(indicators.current_price - indicators.sma_20) / indicators.sma_20
                if distance > 0.05:
                    trend["strength"] = "strong"
        
        # RSI trend
        if indicators.rsi:
            if indicators.rsi > 70:
                trend["momentum"] = "overbought"
            elif indicators.rsi < 30:
                trend["momentum"] = "oversold"
            else:
                trend["momentum"] = "neutral"
        
        return trend
    
    def _generate_signals(self, df: pd.DataFrame, indicators) -> List[Dict]:
        """Generate trading signals"""
        signals = []
        
        # MA Crossover signal
        if indicators.sma_20 and indicators.sma_50:
            if indicators.sma_20 > indicators.sma_50:
                signals.append({
                    "type": "MA_CROSSOVER",
                    "signal": "BUY",
                    "description": "20-day SMA crossed above 50-day SMA",
                    "confidence": "medium"
                })
            elif indicators.sma_20 < indicators.sma_50:
                signals.append({
                    "type": "MA_CROSSOVER",
                    "signal": "SELL",
                    "description": "20-day SMA crossed below 50-day SMA",
                    "confidence": "medium"
                })
        
        # RSI signals
        if indicators.rsi:
            if indicators.rsi < 30:
                signals.append({
                    "type": "RSI_OVERSOLD",
                    "signal": "BUY",
                    "description": "RSI indicates oversold conditions",
                    "confidence": "medium"
                })
            elif indicators.rsi > 70:
                signals.append({
                    "type": "RSI_OVERBOUGHT",
                    "signal": "SELL",
                    "description": "RSI indicates overbought conditions",
                    "confidence": "medium"
                })
        
        return signals
    
    def _identify_entry_zones(self, indicators, df: pd.DataFrame) -> List[Dict]:
        """Identify optimal entry zones"""
        zones = []
        
        if indicators.support_level and indicators.current_price:
            # Entry zone near support
            zones.append({
                "type": "support_entry",
                "price_range": [
                    indicators.support_level * 0.98,
                    indicators.support_level * 1.02
                ],
                "confidence": "high",
                "rationale": "Price near support level"
            })
        
        if indicators.resistance_level and indicators.current_price:
            # Breakout zone
            zones.append({
                "type": "breakout_entry",
                "price_range": [
                    indicators.resistance_level * 0.99,
                    indicators.resistance_level * 1.01
                ],
                "confidence": "medium",
                "rationale": "Potential breakout above resistance"
            })
        
        return zones

