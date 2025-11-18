"""
Multi-agent system for equity research report generation
"""
from .data_engineer import DataEngineerAgent
from .quant import QuantAgent
from .fundamentals import FundamentalsAgent
from .sentiment import SentimentAgent
from .valuation import ValuationAgent
from .editor import EditorAgent
from .validator import ValidatorAgent

__all__ = [
    "DataEngineerAgent",
    "QuantAgent",
    "FundamentalsAgent",
    "SentimentAgent",
    "ValuationAgent",
    "EditorAgent",
    "ValidatorAgent"
]

