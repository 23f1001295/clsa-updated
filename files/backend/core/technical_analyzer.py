"""
Technical Analysis Engine
Calculates technical indicators, support/resistance, and trade recommendations
"""
from typing import Dict, Optional, List
import pandas as pd
import numpy as np
from models.schemas import TechnicalIndicators, TradeRecommendation


class TechnicalAnalyzer:
    """Technical analysis engine for equity research"""
    
    @staticmethod
    def calculate_sma(prices: pd.Series, window: int) -> pd.Series:
        """Calculate Simple Moving Average"""
        return prices.rolling(window=window).mean()
    
    @staticmethod
    def calculate_rsi(prices: pd.Series, window: int = 14) -> pd.Series:
        """Calculate Relative Strength Index"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    @staticmethod
    def calculate_macd(prices: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> Dict[str, pd.Series]:
        """Calculate MACD indicator"""
        ema_fast = prices.ewm(span=fast, adjust=False).mean()
        ema_slow = prices.ewm(span=slow, adjust=False).mean()
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()
        return {
            'macd': macd_line,
            'signal': signal_line,
            'histogram': macd_line - signal_line
        }
    
    @staticmethod
    def calculate_bollinger_bands(prices: pd.Series, window: int = 20, num_std: float = 2) -> Dict[str, pd.Series]:
        """Calculate Bollinger Bands"""
        sma = prices.rolling(window=window).mean()
        std = prices.rolling(window=window).std()
        upper = sma + (std * num_std)
        lower = sma - (std * num_std)
        return {
            'upper': upper,
            'middle': sma,
            'lower': lower
        }
    
    @staticmethod
    def find_support_resistance(prices: pd.Series, window: int = 20) -> Dict[str, float]:
        """
        Find support and resistance levels using local minima/maxima.
        """
        # Use rolling min/max for support/resistance
        rolling_min = prices.rolling(window=window).min()
        rolling_max = prices.rolling(window=window).max()
        
        # Support: recent local minima
        support = rolling_min.iloc[-window:].min()
        
        # Resistance: recent local maxima
        resistance = rolling_max.iloc[-window:].max()
        
        return {
            'support': float(support),
            'resistance': float(resistance)
        }
    
    @staticmethod
    def calculate_indicators(ohlc_data: pd.DataFrame) -> TechnicalIndicators:
        """
        Calculate all technical indicators from OHLC data.
        """
        if ohlc_data.empty:
            raise ValueError("OHLC data is empty")
        
        close = ohlc_data['Close'] if 'Close' in ohlc_data.columns else ohlc_data.iloc[:, -1]
        current_price = float(close.iloc[-1])
        
        # Calculate indicators
        sma_20 = TechnicalAnalyzer.calculate_sma(close, 20)
        sma_50 = TechnicalAnalyzer.calculate_sma(close, 50)
        sma_200 = TechnicalAnalyzer.calculate_sma(close, 200)
        rsi = TechnicalAnalyzer.calculate_rsi(close)
        macd_data = TechnicalAnalyzer.calculate_macd(close)
        bb = TechnicalAnalyzer.calculate_bollinger_bands(close)
        sr = TechnicalAnalyzer.find_support_resistance(close)
        
        return TechnicalIndicators(
            current_price=current_price,
            sma_20=float(sma_20.iloc[-1]) if not sma_20.empty else None,
            sma_50=float(sma_50.iloc[-1]) if not sma_50.empty else None,
            sma_200=float(sma_200.iloc[-1]) if not sma_200.empty else None,
            rsi=float(rsi.iloc[-1]) if not rsi.empty else None,
            macd=float(macd_data['macd'].iloc[-1]) if not macd_data['macd'].empty else None,
            macd_signal=float(macd_data['signal'].iloc[-1]) if not macd_data['signal'].empty else None,
            bollinger_upper=float(bb['upper'].iloc[-1]) if not bb['upper'].empty else None,
            bollinger_lower=float(bb['lower'].iloc[-1]) if not bb['lower'].empty else None,
            support_level=sr['support'],
            resistance_level=sr['resistance']
        )
    
    @staticmethod
    def generate_trade_recommendation(
        indicators: TechnicalIndicators,
        price_target: float,
        risk_tolerance: str = "moderate"
    ) -> TradeRecommendation:
        """
        Generate trade entry/exit recommendations based on technical analysis.
        """
        current_price = indicators.current_price
        support = indicators.support_level or current_price * 0.95
        resistance = indicators.resistance_level or current_price * 1.05
        
        # Entry price: current price or slightly below if near support
        if current_price <= support * 1.02:
            entry_price = current_price
        else:
            entry_price = support * 1.01  # Slightly above support
        
        # Target: use provided price target or resistance
        target_price = price_target if price_target > current_price else resistance * 1.02
        
        # Stop loss: below support with buffer
        stop_loss = support * 0.98
        
        # Risk-reward ratio
        risk = entry_price - stop_loss
        reward = target_price - entry_price
        risk_reward = reward / risk if risk > 0 else 0
        
        # Position size based on risk tolerance
        position_size_map = {
            "conservative": 2.0,
            "moderate": 5.0,
            "aggressive": 10.0
        }
        position_size_pct = position_size_map.get(risk_tolerance, 5.0)
        
        # Time horizon based on trend
        if indicators.sma_20 and indicators.sma_50:
            if indicators.sma_20 > indicators.sma_50:
                time_horizon = "3-6 months"
            else:
                time_horizon = "6-12 months"
        else:
            time_horizon = "3-6 months"
        
        rationale = f"Entry at {entry_price:.2f} with target {target_price:.2f} and stop loss {stop_loss:.2f}. "
        rationale += f"Risk-reward ratio: {risk_reward:.2f}:1. "
        if indicators.rsi:
            if indicators.rsi < 30:
                rationale += "RSI indicates oversold conditions. "
            elif indicators.rsi > 70:
                rationale += "RSI indicates overbought conditions. "
        
        return TradeRecommendation(
            entry_price=entry_price,
            target_price=target_price,
            stop_loss=stop_loss,
            risk_reward_ratio=risk_reward,
            position_size_pct=position_size_pct,
            time_horizon=time_horizon,
            rationale=rationale
        )

