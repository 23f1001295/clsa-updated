"use client";
import React, { useEffect, useState } from "react";
import { getResearch, downloadResearchPDF } from "../lib/api";

interface EvidenceEntry {
  text: string;
  source_file: string;
  page: number;
  confidence_score?: number;
}

interface ExecutiveSummary {
  ticker: string;
  company_name: string;
  current_price: number;
  rating: string;
  price_target: number;
  upside_downside: string;
  investment_thesis_summary: string;
  key_drivers: string[];
  key_risks: string[];
  recommendation: string;
}

interface FullReportSection {
  title: string;
  content: string;
  subsections?: Array<{ title: string; content: string }>;
  evidence: EvidenceEntry[];
  charts?: string[];
}

interface FinancialMetrics {
  revenue_ttm?: number;
  net_income_ttm?: number;
  ebitda_ttm?: number;
  ebitda_margin?: number;
  pe_ratio?: number;
  pb_ratio?: number;
  roe?: number;
  roa?: number;
  debt_to_equity?: number;
  current_ratio?: number;
  free_cash_flow_ttm?: number;
  fcf_yield?: number;
}

interface TechnicalIndicators {
  current_price: number;
  sma_20?: number;
  sma_50?: number;
  sma_200?: number;
  rsi?: number;
  macd?: number;
  macd_signal?: number;
  bollinger_upper?: number;
  bollinger_lower?: number;
  support_level?: number;
  resistance_level?: number;
}

interface TradeRecommendation {
  entry_price: number;
  target_price: number;
  stop_loss: number;
  risk_reward_ratio: number;
  position_size_pct?: number;
  time_horizon: string;
  rationale: string;
}

interface SentimentAnalysis {
  overall_sentiment: string;
  sentiment_score: number;
  key_headlines: string[];
  analyst_consensus?: string;
}

interface DCFSensitivity {
  base_case_fair_value: number;
  scenario_analysis: Record<string, number>;
}

interface FullReport {
  ticker: string;
  company_name: string;
  report_date: string;
  analyst_name?: string;
  executive_summary: ExecutiveSummary;
  sections: FullReportSection[];
  financial_metrics: FinancialMetrics;
  dcf_analysis?: DCFSensitivity;
  technical_analysis: TechnicalIndicators;
  trade_recommendation: TradeRecommendation;
  sentiment_analysis: SentimentAnalysis;
}

interface ResearchReportResponse {
  report: FullReport;
  evidence: EvidenceEntry[];
  generated_at: string;
  processing_time_seconds?: number;
}

export default function ResearchViewer() {
  const [ticker, setTicker] = useState("AAPL");
  const [companyName, setCompanyName] = useState("");
  const [report, setReport] = useState<FullReport | null>(null);
  const [evidence, setEvidence] = useState<EvidenceEntry[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [downloadingPDF, setDownloadingPDF] = useState(false);

  const fetchResearch = async () => {
    if (!ticker.trim()) return;
    
    setLoading(true);
    setError(null);
    try {
      const data: ResearchReportResponse = await getResearch(ticker, companyName || undefined);
      setReport(data.report);
      setEvidence(data.evidence || []);
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || "Failed to fetch research report");
      console.error("Error fetching research:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleDownloadPDF = async () => {
    if (!ticker.trim()) return;
    
    setDownloadingPDF(true);
    try {
      const blob = await downloadResearchPDF(ticker);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `research_report_${ticker}_${new Date().toISOString().split('T')[0]}.pdf`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (err: any) {
      alert("Failed to download PDF: " + (err.message || "Unknown error"));
      console.error("Error downloading PDF:", err);
    } finally {
      setDownloadingPDF(false);
    }
  };

  const getRatingColor = (rating: string) => {
    const r = rating.toLowerCase();
    if (r.includes("buy")) return "text-green-600 bg-green-50";
    if (r.includes("sell")) return "text-red-600 bg-red-50";
    return "text-yellow-600 bg-yellow-50";
  };

  const getSentimentColor = (sentiment: string) => {
    const s = sentiment.toLowerCase();
    if (s.includes("positive")) return "text-green-600";
    if (s.includes("negative")) return "text-red-600";
    return "text-gray-600";
  };

  return (
    <div className="max-w-7xl mx-auto p-6">
      <div className="mb-6">
        <h1 className="text-3xl font-bold mb-4">Equity Research Report</h1>
        
        <div className="flex gap-4 items-end mb-4">
          <div className="flex-1">
            <label className="block text-sm font-medium mb-1">Ticker Symbol</label>
            <input
              type="text"
              className="border border-gray-300 rounded-md px-3 py-2 w-full"
              value={ticker}
              onChange={(e) => setTicker(e.target.value.toUpperCase())}
              placeholder="e.g., AAPL, MSFT, RIL"
              onKeyPress={(e) => e.key === "Enter" && fetchResearch()}
            />
          </div>
          <div className="flex-1">
            <label className="block text-sm font-medium mb-1">Company Name (Optional)</label>
            <input
              type="text"
              className="border border-gray-300 rounded-md px-3 py-2 w-full"
              value={companyName}
              onChange={(e) => setCompanyName(e.target.value)}
              placeholder="e.g., Apple Inc."
              onKeyPress={(e) => e.key === "Enter" && fetchResearch()}
            />
          </div>
          <button
            onClick={fetchResearch}
            disabled={loading || !ticker.trim()}
            className="px-6 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed"
          >
            {loading ? "Generating..." : "Generate Report"}
          </button>
          {report && (
            <button
              onClick={handleDownloadPDF}
              disabled={downloadingPDF}
              className="px-6 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 disabled:bg-gray-400 disabled:cursor-not-allowed"
            >
              {downloadingPDF ? "Downloading..." : "Download PDF"}
            </button>
          )}
        </div>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded mb-4">
          {error}
        </div>
      )}

      {loading && (
        <div className="text-center py-12">
          <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
          <p className="mt-4 text-gray-600">Generating comprehensive research report...</p>
          <p className="mt-2 text-sm text-gray-500">This may take 30-60 seconds</p>
        </div>
      )}

      {report && !loading && (
        <div className="space-y-6">
          {/* Header Card */}
          <div className="bg-white border border-gray-200 rounded-lg p-6 shadow-sm">
            <div className="flex justify-between items-start mb-4">
              <div>
                <h2 className="text-2xl font-bold">{report.company_name}</h2>
                <p className="text-gray-600">{report.ticker}</p>
                <p className="text-sm text-gray-500 mt-1">
                  Report Date: {new Date(report.report_date).toLocaleDateString()}
                  {report.analyst_name && ` • Analyst: ${report.analyst_name}`}
                </p>
              </div>
              <div className={`px-4 py-2 rounded-lg font-semibold ${getRatingColor(report.executive_summary.rating)}`}>
                {report.executive_summary.rating}
              </div>
            </div>
            
            <div className="grid grid-cols-3 gap-4 mt-4">
              <div>
                <p className="text-sm text-gray-600">Current Price</p>
                <p className="text-xl font-bold">${report.executive_summary.current_price.toFixed(2)}</p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Price Target</p>
                <p className="text-xl font-bold">${report.executive_summary.price_target.toFixed(2)}</p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Upside/Downside</p>
                <p className={`text-xl font-bold ${report.executive_summary.upside_downside.startsWith('+') ? 'text-green-600' : 'text-red-600'}`}>
                  {report.executive_summary.upside_downside}
                </p>
              </div>
            </div>
          </div>

          {/* Executive Summary */}
          <div className="bg-white border border-gray-200 rounded-lg p-6 shadow-sm">
            <h3 className="text-xl font-bold mb-4">Executive Summary</h3>
            <div className="prose max-w-none">
              <p className="text-gray-700 leading-relaxed">{report.executive_summary.investment_thesis_summary}</p>
            </div>
            
            <div className="grid md:grid-cols-2 gap-6 mt-6">
              <div>
                <h4 className="font-semibold mb-2">Key Drivers</h4>
                <ul className="list-disc list-inside space-y-1 text-gray-700">
                  {report.executive_summary.key_drivers.map((driver, i) => (
                    <li key={i}>{driver}</li>
                  ))}
                </ul>
              </div>
              <div>
                <h4 className="font-semibold mb-2">Key Risks</h4>
                <ul className="list-disc list-inside space-y-1 text-gray-700">
                  {report.executive_summary.key_risks.map((risk, i) => (
                    <li key={i}>{risk}</li>
                  ))}
                </ul>
              </div>
            </div>
            
            <div className="mt-4 p-4 bg-blue-50 rounded-lg">
              <p className="font-semibold mb-1">Recommendation</p>
              <p className="text-gray-700">{report.executive_summary.recommendation}</p>
            </div>
          </div>

          {/* Full Report Sections */}
          {report.sections.map((section, idx) => (
            <div key={idx} className="bg-white border border-gray-200 rounded-lg p-6 shadow-sm">
              <h3 className="text-xl font-bold mb-4">{section.title}</h3>
              <div className="prose max-w-none">
                {section.content.split('\n\n').map((para, pIdx) => (
                  <p key={pIdx} className="text-gray-700 leading-relaxed mb-4">{para}</p>
                ))}
              </div>
              {section.evidence && section.evidence.length > 0 && (
                <div className="mt-4 pt-4 border-t border-gray-200">
                  <p className="text-sm font-semibold text-gray-600 mb-2">Sources:</p>
                  <div className="space-y-2">
                    {section.evidence.slice(0, 3).map((ev, eIdx) => (
                      <p key={eIdx} className="text-xs text-gray-600">
                        "{ev.text.substring(0, 150)}..." 
                        <span className="ml-1 text-gray-500">
                          [{ev.source_file}, p{ev.page}]
                        </span>
                      </p>
                    ))}
                  </div>
                </div>
              )}
            </div>
          ))}

          {/* Financial Metrics */}
          <div className="bg-white border border-gray-200 rounded-lg p-6 shadow-sm">
            <h3 className="text-xl font-bold mb-4">Financial Metrics</h3>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              {report.financial_metrics.revenue_ttm && (
                <div>
                  <p className="text-sm text-gray-600">Revenue (TTM)</p>
                  <p className="text-lg font-semibold">${(report.financial_metrics.revenue_ttm / 1e9).toFixed(2)}B</p>
                </div>
              )}
              {report.financial_metrics.pe_ratio && (
                <div>
                  <p className="text-sm text-gray-600">P/E Ratio</p>
                  <p className="text-lg font-semibold">{report.financial_metrics.pe_ratio.toFixed(2)}</p>
                </div>
              )}
              {report.financial_metrics.ebitda_margin && (
                <div>
                  <p className="text-sm text-gray-600">EBITDA Margin</p>
                  <p className="text-lg font-semibold">{report.financial_metrics.ebitda_margin.toFixed(1)}%</p>
                </div>
              )}
              {report.financial_metrics.roe && (
                <div>
                  <p className="text-sm text-gray-600">ROE</p>
                  <p className="text-lg font-semibold">{report.financial_metrics.roe.toFixed(2)}%</p>
                </div>
              )}
            </div>
          </div>

          {/* Technical Analysis */}
          <div className="bg-white border border-gray-200 rounded-lg p-6 shadow-sm">
            <h3 className="text-xl font-bold mb-4">Technical Analysis</h3>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div>
                <p className="text-sm text-gray-600">Current Price</p>
                <p className="text-lg font-semibold">${report.technical_analysis.current_price.toFixed(2)}</p>
              </div>
              {report.technical_analysis.sma_20 && (
                <div>
                  <p className="text-sm text-gray-600">SMA 20</p>
                  <p className="text-lg font-semibold">${report.technical_analysis.sma_20.toFixed(2)}</p>
                </div>
              )}
              {report.technical_analysis.rsi && (
                <div>
                  <p className="text-sm text-gray-600">RSI</p>
                    <p className={`text-lg font-semibold ${
                      report.technical_analysis.rsi > 70 ? 'text-red-600' : 
                      report.technical_analysis.rsi < 30 ? 'text-green-600' : ''
                    }`}>
                      {report.technical_analysis.rsi.toFixed(2)}
                    </p>
                </div>
              )}
              {report.technical_analysis.support_level && (
                <div>
                  <p className="text-sm text-gray-600">Support</p>
                  <p className="text-lg font-semibold">${report.technical_analysis.support_level.toFixed(2)}</p>
                </div>
              )}
            </div>
          </div>

          {/* Trade Recommendation */}
          <div className="bg-white border border-gray-200 rounded-lg p-6 shadow-sm">
            <h3 className="text-xl font-bold mb-4">Trade Recommendation</h3>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
              <div>
                <p className="text-sm text-gray-600">Entry Price</p>
                <p className="text-lg font-semibold">${report.trade_recommendation.entry_price.toFixed(2)}</p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Target Price</p>
                <p className="text-lg font-semibold text-green-600">${report.trade_recommendation.target_price.toFixed(2)}</p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Stop Loss</p>
                <p className="text-lg font-semibold text-red-600">${report.trade_recommendation.stop_loss.toFixed(2)}</p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Risk/Reward</p>
                <p className="text-lg font-semibold">{report.trade_recommendation.risk_reward_ratio.toFixed(2)}:1</p>
              </div>
            </div>
            <div className="mt-4 p-4 bg-gray-50 rounded-lg">
              <p className="text-sm text-gray-700">{report.trade_recommendation.rationale}</p>
            </div>
          </div>

          {/* DCF Analysis */}
          {report.dcf_analysis && (
            <div className="bg-white border border-gray-200 rounded-lg p-6 shadow-sm">
              <h3 className="text-xl font-bold mb-4">DCF Valuation</h3>
              <div className="mb-4">
                <p className="text-sm text-gray-600">Base Case Fair Value</p>
                <p className="text-2xl font-bold">${report.dcf_analysis.base_case_fair_value.toFixed(2)}</p>
              </div>
              <div className="grid grid-cols-3 gap-4">
                {Object.entries(report.dcf_analysis.scenario_analysis).map(([scenario, value]) => (
                  <div key={scenario}>
                    <p className="text-sm text-gray-600 capitalize">{scenario.replace('_', ' ')}</p>
                    <p className="text-lg font-semibold">${value.toFixed(2)}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Sentiment Analysis */}
          <div className="bg-white border border-gray-200 rounded-lg p-6 shadow-sm">
            <h3 className="text-xl font-bold mb-4">Sentiment Analysis</h3>
            <div className="flex items-center gap-4 mb-4">
              <div>
                <p className="text-sm text-gray-600">Overall Sentiment</p>
                <p className={`text-lg font-semibold ${getSentimentColor(report.sentiment_analysis.overall_sentiment)}`}>
                  {report.sentiment_analysis.overall_sentiment.charAt(0).toUpperCase() + report.sentiment_analysis.overall_sentiment.slice(1)}
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-600">Sentiment Score</p>
                <p className="text-lg font-semibold">{report.sentiment_analysis.sentiment_score.toFixed(2)}</p>
              </div>
              {report.sentiment_analysis.analyst_consensus && (
                <div>
                  <p className="text-sm text-gray-600">Analyst Consensus</p>
                  <p className="text-lg font-semibold">{report.sentiment_analysis.analyst_consensus}</p>
                </div>
              )}
            </div>
            {report.sentiment_analysis.key_headlines.length > 0 && (
              <div>
                <p className="text-sm font-semibold text-gray-600 mb-2">Key Headlines</p>
                <ul className="list-disc list-inside space-y-1 text-sm text-gray-700">
                  {report.sentiment_analysis.key_headlines.slice(0, 5).map((headline, i) => (
                    <li key={i}>{headline}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>

          {/* Evidence Section */}
          {evidence.length > 0 && (
            <div className="bg-white border border-gray-200 rounded-lg p-6 shadow-sm">
              <h3 className="text-xl font-bold mb-4">Evidence & Provenance</h3>
              <div className="space-y-3 max-h-96 overflow-y-auto">
                {evidence.map((ev, i) => (
                  <div key={i} className="p-3 bg-gray-50 rounded border-l-4 border-blue-500">
                    <p className="text-sm text-gray-700 mb-1">"{ev.text.substring(0, 200)}..."</p>
                    <p className="text-xs text-gray-500">
                      Source: {ev.source_file}, Page {ev.page}
                      {ev.confidence_score && ` • Confidence: ${(ev.confidence_score * 100).toFixed(1)}%`}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
