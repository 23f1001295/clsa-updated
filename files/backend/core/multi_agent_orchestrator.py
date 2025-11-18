"""
Multi-Agent LLM Orchestration System
Coordinates specialized AI agents to generate comprehensive equity research reports
"""
import asyncio
from typing import Dict, List, Optional, Any
from datetime import datetime
from core.llm_adapter import get_llm_provider, LLMProvider
from core.rag_pipeline import RAGPipeline
from core.embedding_adapter import EmbeddingAdapter
from core.yfinance_adapter import YFinanceAdapter
from core.financial_calculator import FinancialCalculator
from core.technical_analyzer import TechnicalAnalyzer
from core.sentiment_analyzer import SentimentAnalyzer
from models.schemas import (
    FullReport, ExecutiveSummary, FullReportSection, FinancialMetrics,
    DCFSensitivity, TechnicalIndicators, TradeRecommendation, SentimentAnalysis,
    EvidenceEntry, DCFInputs
)
import pandas as pd


class FinancialAnalystAgent:
    """Specialized agent for financial analysis and valuation"""
    
    def __init__(self, llm: LLMProvider, rag: RAGPipeline):
        self.llm = llm
        self.rag = rag
        self.embedder = EmbeddingAdapter()
    
    async def analyze(self, ticker: str, company_name: str, market_data: Dict, 
                     financial_data: Dict, evidence: List[EvidenceEntry]) -> Dict[str, Any]:
        """Generate financial analysis section"""
        
        # Build context from evidence
        evidence_text = "\n".join([f"[{ev.source_file}, p{ev.page}]: {ev.text[:200]}" 
                                  for ev in evidence[:10]])
        
        prompt = f"""
        As a senior equity research analyst, provide a comprehensive financial analysis for {company_name} ({ticker}).
        
        Market Data:
        - Current Price: ${market_data.get('price', 'N/A')}
        - Market Cap: ${market_data.get('market_cap', 'N/A')}
        - P/E Ratio: {market_data.get('pe_ratio', 'N/A')}
        
        Financial Data:
        {financial_data}
        
        Evidence from Research Documents:
        {evidence_text}
        
        Provide analysis covering:
        1. Revenue trends and growth drivers
        2. Profitability and margin analysis
        3. Balance sheet strength
        4. Cash flow generation
        5. Key financial ratios and peer comparison
        6. Valuation assessment
        
        Be specific with numbers and cite sources from evidence where applicable.
        """
        
        system_prompt = "You are a senior equity research analyst at a top-tier investment bank. Provide detailed, data-driven financial analysis."
        
        analysis = await self.llm.generate(prompt, system_prompt=system_prompt)
        
        return {
            "content": analysis,
            "title": "Financial Analysis"
        }


class TechnicalAnalystAgent:
    """Specialized agent for technical analysis"""
    
    def __init__(self, llm: LLMProvider):
        self.llm = llm
    
    async def analyze(self, ticker: str, indicators: TechnicalIndicators, 
                     ohlc_data: pd.DataFrame) -> Dict[str, Any]:
        """Generate technical analysis section"""
        
        prompt = f"""
        As a technical analyst, provide technical analysis for {ticker}.
        
        Current Technical Indicators:
        - Current Price: ${indicators.current_price:.2f}
        - SMA 20: ${indicators.sma_20:.2f if indicators.sma_20 else 'N/A'}
        - SMA 50: ${indicators.sma_50:.2f if indicators.sma_50 else 'N/A'}
        - SMA 200: ${indicators.sma_200:.2f if indicators.sma_200 else 'N/A'}
        - RSI: {indicators.rsi:.2f if indicators.rsi else 'N/A'}
        - MACD: {indicators.macd:.2f if indicators.macd else 'N/A'}
        - Support: ${indicators.support_level:.2f}
        - Resistance: ${indicators.resistance_level:.2f}
        
        Provide analysis covering:
        1. Current trend (bullish/bearish/neutral)
        2. Key support and resistance levels
        3. Momentum indicators (RSI, MACD)
        4. Moving average analysis
        5. Chart patterns if visible
        6. Trading strategy recommendations
        
        Be specific and actionable.
        """
        
        system_prompt = "You are an expert technical analyst. Provide clear, actionable technical analysis."
        
        analysis = await self.llm.generate(prompt, system_prompt=system_prompt)
        
        return {
            "content": analysis,
            "title": "Technical Analysis"
        }


class BusinessAnalystAgent:
    """Specialized agent for business and industry analysis"""
    
    def __init__(self, llm: LLMProvider, rag: RAGPipeline):
        self.llm = llm
        self.rag = rag
        self.embedder = EmbeddingAdapter()
    
    async def analyze(self, ticker: str, company_name: str, 
                     evidence: List[EvidenceEntry]) -> Dict[str, Any]:
        """Generate business and industry analysis"""
        
        evidence_text = "\n".join([f"[{ev.source_file}, p{ev.page}]: {ev.text[:200]}" 
                                  for ev in evidence[:15]])
        
        prompt = f"""
        As a senior equity research analyst, provide comprehensive business and industry analysis for {company_name} ({ticker}).
        
        Evidence from Research Documents:
        {evidence_text}
        
        Provide analysis covering:
        1. Company overview and business model
        2. Industry dynamics and competitive landscape
        3. Market position and competitive advantages
        4. Key business segments and revenue drivers
        5. Growth opportunities and market expansion
        6. Industry trends and headwinds
        7. Management quality and strategy
        
        Cite specific evidence from the provided documents. Be thorough and analytical.
        """
        
        system_prompt = "You are a senior equity research analyst specializing in fundamental business analysis."
        
        analysis = await self.llm.generate(prompt, system_prompt=system_prompt)
        
        return {
            "content": analysis,
            "title": "Business & Industry Analysis"
        }


class RiskAnalystAgent:
    """Specialized agent for risk analysis"""
    
    def __init__(self, llm: LLMProvider, rag: RAGPipeline):
        self.llm = llm
        self.rag = rag
    
    async def analyze(self, ticker: str, company_name: str, 
                     evidence: List[EvidenceEntry]) -> Dict[str, Any]:
        """Generate risk analysis section"""
        
        evidence_text = "\n".join([f"[{ev.source_file}, p{ev.page}]: {ev.text[:200]}" 
                                  for ev in evidence[:10]])
        
        prompt = f"""
        As a risk analyst, identify and analyze key risks for {company_name} ({ticker}).
        
        Evidence from Research Documents:
        {evidence_text}
        
        Provide comprehensive risk analysis covering:
        1. Business and operational risks
        2. Financial risks (leverage, liquidity, etc.)
        3. Market and competitive risks
        4. Regulatory and legal risks
        5. Macroeconomic risks
        6. ESG risks (if applicable)
        
        For each risk, provide:
        - Description
        - Likelihood and potential impact
        - Mitigation factors
        
        Cite evidence where applicable.
        """
        
        system_prompt = "You are a risk analyst specializing in equity research. Identify and analyze risks comprehensively."
        
        analysis = await self.llm.generate(prompt, system_prompt=system_prompt)
        
        return {
            "content": analysis,
            "title": "Risk Analysis"
        }


class MultiAgentOrchestrator:
    """Orchestrates multiple AI agents to generate comprehensive research reports"""
    
    def __init__(self, llm_provider: Optional[str] = None):
        self.llm = get_llm_provider(llm_provider)
        self.embedder = EmbeddingAdapter()
        self.vector_adapter = None  # Will be initialized
        self.rag = None  # Will be initialized
        self.yfinance = YFinanceAdapter()
        self.financial_calc = FinancialCalculator()
        self.technical_analyzer = TechnicalAnalyzer()
        self.sentiment_analyzer = SentimentAnalyzer()
        
        # Initialize agents
        self._init_agents()
    
    def _init_agents(self):
        """Initialize RAG and agents"""
        from core.vector_adapter import VectorAdapter
        from core.rag_pipeline import RAGPipeline
        
        self.vector_adapter = VectorAdapter()
        self.rag = RAGPipeline(vector_adapter=self.vector_adapter)
        
        self.financial_agent = FinancialAnalystAgent(self.llm, self.rag)
        self.technical_agent = TechnicalAnalystAgent(self.llm)
        self.business_agent = BusinessAnalystAgent(self.llm, self.rag)
        self.risk_agent = RiskAnalystAgent(self.llm, self.rag)
    
    async def generate_executive_summary(
        self, ticker: str, company_name: str, current_price: float,
        price_target: float, rating: str, key_drivers: List[str],
        key_risks: List[str], evidence: List[EvidenceEntry]
    ) -> ExecutiveSummary:
        """Generate executive summary using LLM"""
        
        evidence_summary = "\n".join([f"- {ev.text[:150]} [{ev.source_file}]" 
                                      for ev in evidence[:5]])
        
        prompt = f"""
        Generate an executive summary for {company_name} ({ticker}) equity research report.
        
        Key Information:
        - Current Price: ${current_price:.2f}
        - Price Target: ${price_target:.2f}
        - Rating: {rating}
        - Key Drivers: {', '.join(key_drivers)}
        - Key Risks: {', '.join(key_risks)}
        
        Evidence Highlights:
        {evidence_summary}
        
        Provide a concise executive summary (max 500 words) covering:
        1. Investment thesis in 2-3 sentences
        2. Key investment drivers
        3. Main risks
        4. Recommendation and rationale
        
        Output as JSON with fields: investment_thesis_summary, key_drivers (list), key_risks (list), recommendation.
        """
        
        system_prompt = "You are a senior equity research analyst. Write concise, professional executive summaries."
        
        result = await self.llm.generate_json(prompt, system_prompt=system_prompt)
        
        upside_pct = ((price_target - current_price) / current_price * 100) if current_price > 0 else 0
        upside_downside = f"{upside_pct:+.1f}%"
        
        return ExecutiveSummary(
            ticker=ticker,
            company_name=company_name,
            current_price=current_price,
            rating=rating,
            price_target=price_target,
            upside_downside=upside_downside,
            investment_thesis_summary=result.get("investment_thesis_summary", ""),
            key_drivers=result.get("key_drivers", key_drivers),
            key_risks=result.get("key_risks", key_risks),
            recommendation=result.get("recommendation", "")
        )
    
    async def generate_full_report(self, ticker: str, company_name: Optional[str] = None) -> FullReport:
        """
        Generate comprehensive equity research report by orchestrating all agents.
        """
        start_time = datetime.utcnow()
        
        # 1. Fetch market data
        market_data = await self._fetch_market_data(ticker)
        company_name = company_name or market_data.get("company_name", ticker)
        current_price = market_data.get("price", 0)
        
        # 2. Fetch financial data
        financial_data = await self._fetch_financial_data(ticker)
        
        # 3. Fetch OHLC for technical analysis
        ohlc_data = await self._fetch_ohlc_data(ticker)
        
        # 4. RAG retrieval for evidence
        question = f"Generate comprehensive equity research report for {company_name} {ticker}"
        q_emb = self.embedder.embed([question])[0]
        rag_results = self.rag.retrieve(q_emb, top_k=20)
        evidence = [
            EvidenceEntry(
                text=chunk.text[:300],
                source_file=chunk.meta.get("filename", "Unknown"),
                page=chunk.meta.get("page_start", 0),
                confidence_score=chunk.score
            )
            for chunk in rag_results
        ]
        
        # 5. Calculate financial metrics
        financial_metrics = self._calculate_financial_metrics(financial_data, market_data)
        
        # 6. Calculate technical indicators
        technical_indicators = self.technical_analyzer.calculate_indicators(ohlc_data)
        
        # 7. Generate DCF analysis (if sufficient data)
        dcf_analysis = await self._generate_dcf_analysis(ticker, financial_data, market_data)
        
        # 8. Generate trade recommendation
        price_target = market_data.get("target_price", current_price * 1.15)  # Default 15% upside
        trade_recommendation = self.technical_analyzer.generate_trade_recommendation(
            technical_indicators, price_target
        )
        
        # 9. Sentiment analysis
        sentiment_analysis = await self.sentiment_analyzer.analyze(ticker, company_name)
        
        # 10. Generate rating and key drivers/risks (using LLM)
        rating_data = await self._generate_rating(ticker, company_name, current_price, 
                                                  price_target, evidence, financial_metrics)
        rating = rating_data.get("rating", "Hold")
        key_drivers = rating_data.get("drivers", [])
        key_risks = rating_data.get("risks", [])
        
        # 11. Generate executive summary
        exec_summary = await self.generate_executive_summary(
            ticker, company_name, current_price, price_target, rating,
            key_drivers, key_risks, evidence
        )
        
        # 12. Generate full report sections using agents (parallel execution)
        section_tasks = [
            self.business_agent.analyze(ticker, company_name, evidence),
            self.financial_agent.analyze(ticker, company_name, market_data, financial_data, evidence),
            self.technical_agent.analyze(ticker, technical_indicators, ohlc_data),
            self.risk_agent.analyze(ticker, company_name, evidence)
        ]
        
        section_results = await asyncio.gather(*section_tasks)
        
        # 13. Build full report sections
        sections = [
            FullReportSection(
                title=result["title"],
                content=result["content"],
                evidence=evidence[:3] if i < 2 else []  # Add evidence to first 2 sections
            )
            for i, result in enumerate(section_results)
        ]
        
        # 14. Assemble full report
        report = FullReport(
            ticker=ticker,
            company_name=company_name,
            report_date=datetime.utcnow().isoformat(),
            analyst_name="AI Research Team",
            executive_summary=exec_summary,
            sections=sections,
            financial_metrics=financial_metrics,
            dcf_analysis=dcf_analysis,
            technical_analysis=technical_indicators,
            trade_recommendation=trade_recommendation,
            sentiment_analysis=sentiment_analysis
        )
        
        return report
    
    async def _fetch_market_data(self, ticker: str) -> Dict:
        """Fetch market data from yfinance"""
        try:
            import yfinance as yf
            stock = yf.Ticker(ticker)
            info = stock.info
            return {
                "price": info.get("currentPrice", info.get("regularMarketPrice", 0)),
                "market_cap": info.get("marketCap", 0),
                "pe_ratio": info.get("trailingPE", None),
                "company_name": info.get("longName", ticker),
                "target_price": info.get("targetMeanPrice", None)
            }
        except Exception as e:
            return {"price": 0, "market_cap": 0, "company_name": ticker}
    
    async def _fetch_financial_data(self, ticker: str) -> Dict:
        """Fetch financial data from yfinance"""
        try:
            import yfinance as yf
            stock = yf.Ticker(ticker)
            financials = stock.financials
            balance_sheet = stock.balance_sheet
            cashflow = stock.cashflow
            
            return {
                "revenue_ttm": financials.iloc[0, 0] if not financials.empty else 0,
                "net_income_ttm": financials.iloc[-1, 0] if not financials.empty else 0,
                "total_assets": balance_sheet.iloc[0, 0] if not balance_sheet.empty else 0,
                "total_equity": balance_sheet.iloc[-1, 0] if not balance_sheet.empty else 0,
                "fcf_ttm": cashflow.iloc[0, 0] if not cashflow.empty else 0
            }
        except Exception as e:
            return {}
    
    async def _fetch_ohlc_data(self, ticker: str, period: str = "1y") -> pd.DataFrame:
        """Fetch OHLC data from yfinance"""
        try:
            import yfinance as yf
            stock = yf.Ticker(ticker)
            data = stock.history(period=period)
            return data
        except Exception as e:
            return pd.DataFrame()
    
    def _calculate_financial_metrics(self, financial_data: Dict, market_data: Dict) -> FinancialMetrics:
        """Calculate financial metrics"""
        # Simplified calculation - in production, use full financial statements
        return FinancialMetrics(
            revenue_ttm=financial_data.get("revenue_ttm", 0),
            net_income_ttm=financial_data.get("net_income_ttm", 0),
            pe_ratio=market_data.get("pe_ratio", None)
        )
    
    async def _generate_dcf_analysis(self, ticker: str, financial_data: Dict, 
                                    market_data: Dict) -> Optional[DCFSensitivity]:
        """Generate DCF analysis if sufficient data available"""
        # Simplified - in production, use actual financial projections from LLM or data providers
        try:
            revenue_ttm = financial_data.get("revenue_ttm", 0)
            if revenue_ttm > 0:
                # Create simplified DCF inputs
                dcf_inputs = DCFInputs(
                    wacc=0.10,
                    terminal_growth_rate=0.03,
                    forecast_years=5,
                    revenue_projections={
                        "2024": revenue_ttm * 1.10,
                        "2025": revenue_ttm * 1.20,
                        "2026": revenue_ttm * 1.30,
                        "2027": revenue_ttm * 1.40,
                        "2028": revenue_ttm * 1.50
                    },
                    margin_projections={
                        "2024": 0.15, "2025": 0.16, "2026": 0.17, "2027": 0.18, "2028": 0.19
                    }
                )
                return self.financial_calc.calculate_dcf_sensitivity(dcf_inputs)
        except Exception:
            pass
        return None
    
    async def _generate_rating(self, ticker: str, company_name: str, current_price: float,
                              price_target: float, evidence: List[EvidenceEntry],
                              financial_metrics: FinancialMetrics) -> Dict:
        """Generate rating and key drivers/risks using LLM"""
        
        evidence_text = "\n".join([f"- {ev.text[:150]}" for ev in evidence[:5]])
        
        prompt = f"""
        As a senior equity research analyst, determine the investment rating for {company_name} ({ticker}).
        
        Current Price: ${current_price:.2f}
        Price Target: ${price_target:.2f}
        
        Financial Metrics:
        - P/E Ratio: {financial_metrics.pe_ratio or 'N/A'}
        - Revenue TTM: ${financial_metrics.revenue_ttm:,.0f if financial_metrics.revenue_ttm else 'N/A'}
        
        Evidence:
        {evidence_text}
        
        Provide:
        1. Rating: Buy, Hold, or Sell
        2. Top 5 key investment drivers
        3. Top 5 key risks
        
        Output as JSON with fields: rating, drivers (list), risks (list).
        """
        
        system_prompt = "You are a senior equity research analyst. Provide objective, data-driven ratings."
        
        result = await self.llm.generate_json(prompt, system_prompt=system_prompt)
        return result

