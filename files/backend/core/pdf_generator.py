"""
PDF Generator for Research Reports
Generates professional PDF reports with charts, tables, and formatting
"""
from typing import Optional
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from models.schemas import FullReport
from datetime import datetime


class PDFGenerator:
    """Generate professional PDF research reports"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=30,
            alignment=TA_CENTER
        ))
        
        self.styles.add(ParagraphStyle(
            name='SectionHeading',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=12,
            spaceBefore=12
        ))
        
        self.styles.add(ParagraphStyle(
            name='BodyText',
            parent=self.styles['Normal'],
            fontSize=10,
            leading=14,
            alignment=TA_JUSTIFY
        ))
    
    def generate_pdf(self, report: FullReport) -> bytes:
        """Generate PDF from research report"""
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.75*inch, bottomMargin=0.75*inch)
        
        story = []
        
        # Title Page
        story.append(Spacer(1, 2*inch))
        story.append(Paragraph(f"<b>{report.company_name}</b>", self.styles['CustomTitle']))
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph(f"<b>{report.ticker}</b>", self.styles['Heading2']))
        story.append(Spacer(1, 0.5*inch))
        story.append(Paragraph("Equity Research Report", self.styles['Heading3']))
        story.append(Spacer(1, 0.3*inch))
        story.append(Paragraph(f"Date: {datetime.fromisoformat(report.report_date).strftime('%B %d, %Y')}", self.styles['Normal']))
        if report.analyst_name:
            story.append(Paragraph(f"Analyst: {report.analyst_name}", self.styles['Normal']))
        story.append(PageBreak())
        
        # Executive Summary
        story.append(Paragraph("Executive Summary", self.styles['SectionHeading']))
        story.append(Spacer(1, 0.1*inch))
        
        exec_summary = report.executive_summary
        story.append(Paragraph(f"<b>Rating:</b> {exec_summary.rating} | <b>Price Target:</b> ${exec_summary.price_target:.2f} | <b>Current Price:</b> ${exec_summary.current_price:.2f}", self.styles['BodyText']))
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph(f"<b>Upside/Downside:</b> {exec_summary.upside_downside}", self.styles['BodyText']))
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph(f"<b>Investment Thesis:</b>", self.styles['BodyText']))
        story.append(Paragraph(exec_summary.investment_thesis_summary, self.styles['BodyText']))
        story.append(Spacer(1, 0.2*inch))
        
        story.append(Paragraph("<b>Key Drivers:</b>", self.styles['BodyText']))
        for driver in exec_summary.key_drivers:
            story.append(Paragraph(f"• {driver}", self.styles['BodyText']))
        story.append(Spacer(1, 0.2*inch))
        
        story.append(Paragraph("<b>Key Risks:</b>", self.styles['BodyText']))
        for risk in exec_summary.key_risks:
            story.append(Paragraph(f"• {risk}", self.styles['BodyText']))
        story.append(Spacer(1, 0.2*inch))
        
        story.append(Paragraph(f"<b>Recommendation:</b> {exec_summary.recommendation}", self.styles['BodyText']))
        story.append(PageBreak())
        
        # Full Report Sections
        for section in report.sections:
            story.append(Paragraph(section.title, self.styles['SectionHeading']))
            story.append(Spacer(1, 0.1*inch))
            
            # Split content into paragraphs
            paragraphs = section.content.split('\n\n')
            for para in paragraphs:
                if para.strip():
                    story.append(Paragraph(para.strip(), self.styles['BodyText']))
                    story.append(Spacer(1, 0.1*inch))
            
            # Add evidence if available
            if section.evidence:
                story.append(Spacer(1, 0.2*inch))
                story.append(Paragraph("<b>Sources:</b>", self.styles['BodyText']))
                for ev in section.evidence[:3]:  # Limit to 3 evidence items per section
                    story.append(Paragraph(
                        f"• {ev.text[:150]}... [{ev.source_file}, p{ev.page}]",
                        self.styles['BodyText']
                    ))
            
            story.append(PageBreak())
        
        # Financial Metrics
        story.append(Paragraph("Financial Metrics", self.styles['SectionHeading']))
        story.append(Spacer(1, 0.1*inch))
        
        metrics = report.financial_metrics
        metrics_data = [
            ["Metric", "Value"],
            ["Revenue (TTM)", f"${metrics.revenue_ttm:,.0f}" if metrics.revenue_ttm else "N/A"],
            ["Net Income (TTM)", f"${metrics.net_income_ttm:,.0f}" if metrics.net_income_ttm else "N/A"],
            ["EBITDA (TTM)", f"${metrics.ebitda_ttm:,.0f}" if metrics.ebitda_ttm else "N/A"],
            ["EBITDA Margin", f"{metrics.ebitda_margin:.1f}%" if metrics.ebitda_margin else "N/A"],
            ["P/E Ratio", f"{metrics.pe_ratio:.2f}" if metrics.pe_ratio else "N/A"],
            ["P/B Ratio", f"{metrics.pb_ratio:.2f}" if metrics.pb_ratio else "N/A"],
            ["ROE", f"{metrics.roe:.2f}%" if metrics.roe else "N/A"],
            ["ROA", f"{metrics.roa:.2f}%" if metrics.roa else "N/A"],
            ["Debt/Equity", f"{metrics.debt_to_equity:.2f}" if metrics.debt_to_equity else "N/A"],
            ["Free Cash Flow (TTM)", f"${metrics.free_cash_flow_ttm:,.0f}" if metrics.free_cash_flow_ttm else "N/A"],
        ]
        
        metrics_table = Table(metrics_data, colWidths=[3*inch, 2*inch])
        metrics_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(metrics_table)
        story.append(PageBreak())
        
        # Technical Analysis
        story.append(Paragraph("Technical Analysis", self.styles['SectionHeading']))
        story.append(Spacer(1, 0.1*inch))
        
        tech = report.technical_analysis
        tech_data = [
            ["Indicator", "Value"],
            ["Current Price", f"${tech.current_price:.2f}"],
            ["SMA 20", f"${tech.sma_20:.2f}" if tech.sma_20 else "N/A"],
            ["SMA 50", f"${tech.sma_50:.2f}" if tech.sma_50 else "N/A"],
            ["SMA 200", f"${tech.sma_200:.2f}" if tech.sma_200 else "N/A"],
            ["RSI", f"{tech.rsi:.2f}" if tech.rsi else "N/A"],
            ["Support Level", f"${tech.support_level:.2f}"],
            ["Resistance Level", f"${tech.resistance_level:.2f}"],
        ]
        
        tech_table = Table(tech_data, colWidths=[3*inch, 2*inch])
        tech_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(tech_table)
        story.append(PageBreak())
        
        # Trade Recommendation
        story.append(Paragraph("Trade Recommendation", self.styles['SectionHeading']))
        story.append(Spacer(1, 0.1*inch))
        
        trade = report.trade_recommendation
        story.append(Paragraph(f"<b>Entry Price:</b> ${trade.entry_price:.2f}", self.styles['BodyText']))
        story.append(Paragraph(f"<b>Target Price:</b> ${trade.target_price:.2f}", self.styles['BodyText']))
        story.append(Paragraph(f"<b>Stop Loss:</b> ${trade.stop_loss:.2f}", self.styles['BodyText']))
        story.append(Paragraph(f"<b>Risk-Reward Ratio:</b> {trade.risk_reward_ratio:.2f}:1", self.styles['BodyText']))
        story.append(Paragraph(f"<b>Time Horizon:</b> {trade.time_horizon}", self.styles['BodyText']))
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph(f"<b>Rationale:</b> {trade.rationale}", self.styles['BodyText']))
        story.append(PageBreak())
        
        # DCF Analysis (if available)
        if report.dcf_analysis:
            story.append(Paragraph("DCF Valuation Analysis", self.styles['SectionHeading']))
            story.append(Spacer(1, 0.1*inch))
            story.append(Paragraph(f"<b>Base Case Fair Value:</b> ${report.dcf_analysis.base_case_fair_value:.2f}", self.styles['BodyText']))
            story.append(Spacer(1, 0.2*inch))
            story.append(Paragraph("<b>Scenario Analysis:</b>", self.styles['BodyText']))
            for scenario, value in report.dcf_analysis.scenario_analysis.items():
                story.append(Paragraph(f"• {scenario.replace('_', ' ').title()}: ${value:.2f}", self.styles['BodyText']))
            story.append(PageBreak())
        
        # Sentiment Analysis
        story.append(Paragraph("Sentiment Analysis", self.styles['SectionHeading']))
        story.append(Spacer(1, 0.1*inch))
        sentiment = report.sentiment_analysis
        story.append(Paragraph(f"<b>Overall Sentiment:</b> {sentiment.overall_sentiment.title()}", self.styles['BodyText']))
        story.append(Paragraph(f"<b>Sentiment Score:</b> {sentiment.sentiment_score:.2f}", self.styles['BodyText']))
        if sentiment.analyst_consensus:
            story.append(Paragraph(f"<b>Analyst Consensus:</b> {sentiment.analyst_consensus}", self.styles['BodyText']))
        if sentiment.key_headlines:
            story.append(Spacer(1, 0.2*inch))
            story.append(Paragraph("<b>Key Headlines:</b>", self.styles['BodyText']))
            for headline in sentiment.key_headlines[:5]:
                story.append(Paragraph(f"• {headline}", self.styles['BodyText']))
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        return buffer.getvalue()

