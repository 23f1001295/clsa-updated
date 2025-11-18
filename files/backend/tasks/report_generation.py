"""
Async task for report generation - coordinates all agents
"""
import asyncio
from typing import Dict, Any
from datetime import datetime
from core.job_queue import JobQueue, JobStatus
from core.agents import (
    DataEngineerAgent, QuantAgent, FundamentalsAgent,
    SentimentAgent, ValuationAgent, EditorAgent, ValidatorAgent
)
from core.retrieval.rag_retriever import RAGRetriever
from core.vector_adapter import VectorAdapter
from core.embedding_adapter import EmbeddingAdapter
from core.pdf_generator import PDFGenerator
from core.yfinance_adapter import YFinanceAdapter
import os


class ReportGenerationTask:
    """Orchestrates report generation pipeline"""
    
    def __init__(self):
        self.job_queue = JobQueue()
        self.yfinance = YFinanceAdapter()
        self.embedder = EmbeddingAdapter()
        self.vector_adapter = VectorAdapter()
        self.rag_retriever = RAGRetriever(self.vector_adapter, self.embedder)
        
        # Initialize agents
        self.data_engineer = DataEngineerAgent()
        self.quant = QuantAgent()
        self.fundamentals = FundamentalsAgent()
        self.sentiment = SentimentAgent()
        self.valuation = ValuationAgent()
        self.editor = EditorAgent(llm_provider=os.getenv("LLM_PROVIDER", "gemini"))
        self.validator = ValidatorAgent()
        
        self.pdf_generator = PDFGenerator()
    
    async def execute(self, job_id: str, ticker: str, company_name: str = None, mode: str = "draft"):
        """Execute full report generation pipeline"""
        try:
            # Update status to running
            self.job_queue.update_job_status(job_id, JobStatus.RUNNING, progress=0.0)
            
            # Step 1: Data Engineering (10%)
            self.job_queue.update_job_status(job_id, JobStatus.RUNNING, progress=0.1)
            data_output = await self.data_engineer.execute(ticker)
            
            # Get company name if not provided
            if not company_name:
                company_name = data_output.get("fundamentals", {}).get("company_info", {}).get("company_name", ticker)
            
            # Step 2: RAG Retrieval (20%)
            self.job_queue.update_job_status(job_id, JobStatus.RUNNING, progress=0.2)
            query = f"Generate comprehensive equity research report for {company_name} {ticker}"
            rag_results = self.rag_retriever.retrieve_with_provenance(query, top_k=20, ticker=ticker)
            evidence_chunks = rag_results["chunks"]
            
            # Step 3: Parallel agent execution (30-60%)
            self.job_queue.update_job_status(job_id, JobStatus.RUNNING, progress=0.3)
            
            # Run agents in parallel
            quant_task = self.quant.execute(ticker, data_output.get("ohlc_data", {}))
            fundamentals_task = self.fundamentals.execute(
                ticker,
                data_output.get("fundamentals", {}),
                data_output.get("fundamentals", {}).get("company_info", {})
            )
            sentiment_task = self.sentiment.execute(ticker, company_name)
            
            quant_output, fundamentals_output, sentiment_output = await asyncio.gather(
                quant_task, fundamentals_task, sentiment_task
            )
            
            # Step 4: Valuation (70%)
            self.job_queue.update_job_status(job_id, JobStatus.RUNNING, progress=0.7)
            valuation_output = await self.valuation.execute(
                ticker,
                fundamentals_output.get("dcf_inputs", {}),
                data_output.get("fundamentals", {}).get("company_info", {}),
                data_output.get("fundamentals", {})
            )
            
            # Step 5: Editor synthesis (80%)
            self.job_queue.update_job_status(job_id, JobStatus.RUNNING, progress=0.8)
            agent_outputs = {
                "data_engineer": data_output,
                "quant": quant_output,
                "fundamentals": fundamentals_output,
                "sentiment": sentiment_output,
                "valuation": valuation_output
            }
            
            editor_output = await self.editor.execute(
                ticker, company_name, agent_outputs, evidence_chunks
            )
            
            # Step 6: Validation (90%)
            self.job_queue.update_job_status(job_id, JobStatus.RUNNING, progress=0.9)
            validation_output = await self.validator.execute(
                editor_output, agent_outputs, data_output
            )
            
            # Step 7: PDF Generation (95%)
            self.job_queue.update_job_status(job_id, JobStatus.RUNNING, progress=0.95)
            
            # Build full report structure
            full_report = self._build_full_report(
                ticker, company_name, editor_output, agent_outputs, validation_output
            )
            
            # Generate PDF
            pdf_bytes = self.pdf_generator.generate_pdf(full_report)
            
            # Store PDF (in production, upload to S3)
            pdf_url = await self._store_pdf(job_id, ticker, pdf_bytes)
            
            # Step 8: Complete (100%)
            result = {
                "executive_summary": editor_output["executive_summary"],
                "full_report_json": full_report.dict(),
                "pdf_url": pdf_url,
                "provenance_index": editor_output["provenance_index"],
                "agent_logs": self._build_agent_logs(agent_outputs),
                "validation_warnings": validation_output.get("warnings", [])
            }
            
            self.job_queue.update_job_status(
                job_id, JobStatus.COMPLETED, result=result, progress=1.0
            )
            
        except Exception as e:
            import traceback
            error_msg = f"Report generation failed: {str(e)}\n{traceback.format_exc()}"
            self.job_queue.update_job_status(job_id, JobStatus.FAILED, error=error_msg)
    
    def _build_full_report(self, ticker: str, company_name: str, editor_output: Dict,
                          agent_outputs: Dict, validation_output: Dict):
        """Build FullReport object from components"""
        from models.schemas import (
            FullReport, ExecutiveSummary, FullReportSection,
            FinancialMetrics, TechnicalIndicators, TradeRecommendation,
            SentimentAnalysis, DCFSensitivity
        )
        from core.technical_analyzer import TechnicalAnalyzer
        
        # Build executive summary
        exec_sum_data = editor_output["executive_summary"]
        exec_summary = ExecutiveSummary(
            ticker=ticker,
            company_name=company_name,
            current_price=agent_outputs["data_engineer"].get("ohlc_data", {}).get("latest_price", 0),
            rating=exec_sum_data.get("rating", "Hold"),
            price_target=exec_sum_data.get("price_target", 0),
            upside_downside=f"{((exec_sum_data.get('price_target', 0) - agent_outputs['data_engineer'].get('ohlc_data', {}).get('latest_price', 0)) / agent_outputs['data_engineer'].get('ohlc_data', {}).get('latest_price', 1) * 100):+.1f}%",
            investment_thesis_summary=exec_sum_data.get("investment_thesis_summary", ""),
            key_drivers=exec_sum_data.get("key_drivers", [])[:5],
            key_risks=exec_sum_data.get("key_risks", [])[:5],
            recommendation=exec_sum_data.get("recommendation", "")
        )
        
        # Build report sections
        sections = []
        for section_data in editor_output.get("full_report_sections", []):
            sections.append(FullReportSection(
                title=section_data.get("title", ""),
                content=section_data.get("content", ""),
                evidence=[]  # Would populate from citations
            ))
        
        # Build technical indicators
        tech_data = agent_outputs["quant"].get("technical_indicators", {})
        technical_indicators = TechnicalIndicators(**tech_data) if tech_data else TechnicalIndicators(
            current_price=agent_outputs["data_engineer"].get("ohlc_data", {}).get("latest_price", 0)
        )
        
        # Build trade recommendation
        trade_data = agent_outputs["quant"].get("entry_zones", [])
        entry_zone = trade_data[0] if trade_data else {}
        trade_recommendation = TradeRecommendation(
            entry_price=entry_zone.get("price_range", [0, 0])[0],
            target_price=exec_sum_data.get("price_target", 0),
            stop_loss=exec_sum_data.get("stop_loss", 0),
            risk_reward_ratio=2.0,  # Would calculate
            time_horizon="3-6 months",
            rationale="Based on technical and fundamental analysis"
        )
        
        # Build sentiment
        sent_data = agent_outputs["sentiment"]
        sentiment_analysis = SentimentAnalysis(
            overall_sentiment=sent_data.get("overall_sentiment", "neutral"),
            sentiment_score=sent_data.get("sentiment_score", 0.0),
            key_headlines=sent_data.get("key_headlines", [])
        )
        
        # Build financial metrics (simplified)
        financial_metrics = FinancialMetrics()
        
        # Build DCF analysis
        dcf_sensitivity = None
        if "valuation" in agent_outputs:
            dcf_data = agent_outputs["valuation"].get("dcf_sensitivity", {})
            if dcf_data:
                dcf_sensitivity = DCFSensitivity(**dcf_data)
        
        return FullReport(
            ticker=ticker,
            company_name=company_name,
            report_date=datetime.utcnow().isoformat(),
            analyst_name="AI Research Team",
            executive_summary=exec_summary,
            sections=sections,
            financial_metrics=financial_metrics,
            dcf_analysis=dcf_sensitivity,
            technical_analysis=technical_indicators,
            trade_recommendation=trade_recommendation,
            sentiment_analysis=sentiment_analysis
        )
    
    def _build_agent_logs(self, agent_outputs: Dict) -> List[Dict]:
        """Build agent execution logs"""
        logs = []
        for agent_name, output in agent_outputs.items():
            logs.append({
                "agent": agent_name,
                "status": "completed",
                "timestamp": datetime.utcnow().isoformat(),
                "output_keys": list(output.keys()) if isinstance(output, dict) else []
            })
        return logs
    
    async def _store_pdf(self, job_id: str, ticker: str, pdf_bytes: bytes) -> str:
        """Store PDF and return URL"""
        # In production, upload to S3/MinIO
        # For now, return placeholder URL
        return f"/api/sources/pdf/{job_id}_{ticker}.pdf"

