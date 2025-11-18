from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

class EvidenceEntry(BaseModel):
    text: str
    source_file: str
    page: int
    confidence_score: Optional[float] = None

class AnalystNoteSection(BaseModel):
    investment_thesis: str
    business_summary: str
    drivers: List[str]
    risks: List[str]
    valuation_inputs: Dict
    evidence: List[EvidenceEntry]

class AnalystNote(BaseModel):
    ticker: str
    date: str
    rating: str
    price_target: float
    confidence: str
    sections: AnalystNoteSection

# Enhanced schemas for production-grade research reports

class FinancialMetrics(BaseModel):
    """Financial metrics and ratios"""
    revenue_ttm: Optional[float] = None
    revenue_growth_yoy: Optional[float] = None
    net_income_ttm: Optional[float] = None
    net_income_growth_yoy: Optional[float] = None
    ebitda_ttm: Optional[float] = None
    ebitda_margin: Optional[float] = None
    pe_ratio: Optional[float] = None
    pb_ratio: Optional[float] = None
    ev_ebitda: Optional[float] = None
    roe: Optional[float] = None
    roa: Optional[float] = None
    debt_to_equity: Optional[float] = None
    current_ratio: Optional[float] = None
    free_cash_flow_ttm: Optional[float] = None
    fcf_yield: Optional[float] = None

class DCFInputs(BaseModel):
    """DCF valuation inputs"""
    wacc: float = Field(..., description="Weighted Average Cost of Capital")
    terminal_growth_rate: float = Field(..., description="Terminal growth rate (perpetuity)")
    forecast_years: int = Field(default=5, description="Number of forecast years")
    revenue_projections: Dict[str, float] = Field(..., description="Revenue projections by year")
    margin_projections: Dict[str, float] = Field(..., description="Margin projections by year")
    capex_as_pct_revenue: float = Field(default=0.05, description="Capex as % of revenue")
    nwc_as_pct_revenue: float = Field(default=0.10, description="Net working capital as % of revenue")

class DCFSensitivity(BaseModel):
    """DCF sensitivity analysis"""
    base_case_fair_value: float
    wacc_sensitivity: Dict[str, float] = Field(..., description="Fair value at different WACC levels")
    growth_sensitivity: Dict[str, float] = Field(..., description="Fair value at different growth rates")
    scenario_analysis: Dict[str, float] = Field(..., description="Bull/base/bear case valuations")

class TechnicalIndicators(BaseModel):
    """Technical analysis indicators"""
    current_price: float
    sma_20: Optional[float] = None
    sma_50: Optional[float] = None
    sma_200: Optional[float] = None
    rsi: Optional[float] = None
    macd: Optional[float] = None
    macd_signal: Optional[float] = None
    bollinger_upper: Optional[float] = None
    bollinger_lower: Optional[float] = None
    support_level: Optional[float] = None
    resistance_level: Optional[float] = None

class TradeRecommendation(BaseModel):
    """Trade entry/exit recommendations"""
    entry_price: float
    target_price: float
    stop_loss: float
    risk_reward_ratio: float
    position_size_pct: Optional[float] = Field(None, description="Recommended position size as % of portfolio")
    time_horizon: str = Field(..., description="Expected time horizon (e.g., '3-6 months')")
    rationale: str

class SentimentAnalysis(BaseModel):
    """Sentiment analysis from news/social"""
    overall_sentiment: str = Field(..., description="positive/neutral/negative")
    sentiment_score: float = Field(..., ge=-1.0, le=1.0, description="Sentiment score from -1 to 1")
    news_sentiment: Optional[Dict[str, Any]] = None
    social_sentiment: Optional[Dict[str, Any]] = None
    key_headlines: List[str] = []
    analyst_consensus: Optional[str] = None

class ExecutiveSummary(BaseModel):
    """Executive Summary section"""
    ticker: str
    company_name: str
    current_price: float
    rating: str = Field(..., description="Buy/Hold/Sell")
    price_target: float
    upside_downside: str = Field(..., description="Upside/downside percentage")
    investment_thesis_summary: str = Field(..., max_length=500)
    key_drivers: List[str] = Field(..., max_items=5)
    key_risks: List[str] = Field(..., max_items=5)
    recommendation: str = Field(..., description="Detailed recommendation")

class FullReportSection(BaseModel):
    """Individual section of full report"""
    title: str
    content: str
    subsections: Optional[List[Dict[str, str]]] = None
    evidence: List[EvidenceEntry] = []
    charts: Optional[List[str]] = None  # Chart identifiers/URLs

class FullReport(BaseModel):
    """Complete research report"""
    ticker: str
    company_name: str
    report_date: str
    analyst_name: Optional[str] = None
    executive_summary: ExecutiveSummary
    sections: List[FullReportSection] = Field(..., description="Full report sections")
    financial_metrics: FinancialMetrics
    dcf_analysis: Optional[DCFSensitivity] = None
    technical_analysis: TechnicalIndicators
    trade_recommendation: TradeRecommendation
    sentiment_analysis: SentimentAnalysis
    appendix: Optional[Dict[str, Any]] = None

class ResearchReportResponse(BaseModel):
    """API response for research report"""
    report: FullReport
    evidence: List[EvidenceEntry]
    generated_at: str
    processing_time_seconds: Optional[float] = None

class ResearchDoc(BaseModel):
    id: int
    ticker: str
    document_name: str
    upload_time: str
    status: str

class IngestionLog(BaseModel):
    id: int
    doc_id: int
    status: str
    started_at: str