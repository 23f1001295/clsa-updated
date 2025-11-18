"""
Sentiment Agent: Aggregates news, social sentiment, analyst recommendations
"""
from typing import Dict, List, Optional
from core.sentiment_analyzer import SentimentAnalyzer
from core.yfinance_adapter import YFinanceAdapter


class SentimentAgent:
    """Analyzes sentiment from multiple sources"""
    
    def __init__(self):
        self.sentiment_analyzer = SentimentAnalyzer()
        self.yfinance = YFinanceAdapter()
    
    async def execute(self, ticker: str, company_name: str) -> Dict[str, Any]:
        """
        Execute sentiment analysis.
        
        Returns:
            {
                "overall_sentiment": str,
                "sentiment_score": float,
                "news_sentiment": Dict,
                "social_sentiment": Dict,
                "analyst_consensus": Dict,
                "key_headlines": List[str]
            }
        """
        # Get sentiment analysis
        sentiment = await self.sentiment_analyzer.analyze(ticker, company_name)
        
        # Get analyst recommendations from yfinance
        recommendations = self.yfinance.fetch_recommendations(ticker)
        
        # Aggregate analyst consensus
        analyst_consensus = self._aggregate_analyst_consensus(recommendations)
        
        return {
            "overall_sentiment": sentiment.overall_sentiment,
            "sentiment_score": sentiment.sentiment_score,
            "news_sentiment": sentiment.news_sentiment,
            "social_sentiment": sentiment.social_sentiment,
            "analyst_consensus": analyst_consensus,
            "key_headlines": sentiment.key_headlines,
            "recommendations_history": recommendations
        }
    
    def _aggregate_analyst_consensus(self, recommendations: List[Dict]) -> Dict:
        """Aggregate analyst recommendations"""
        if not recommendations:
            return {
                "consensus_rating": "N/A",
                "target_price": None,
                "recommendation_count": 0
            }
        
        # Count ratings
        rating_counts = {}
        target_prices = []
        
        for rec in recommendations:
            # Extract rating and target if available
            # Format varies by data source
            rating = rec.get("rating", "").upper() if isinstance(rec.get("rating"), str) else "UNKNOWN"
            rating_counts[rating] = rating_counts.get(rating, 0) + 1
            
            if "target" in rec or "priceTarget" in rec:
                target = rec.get("target") or rec.get("priceTarget")
                if target:
                    target_prices.append(float(target))
        
        # Determine consensus
        if rating_counts:
            consensus_rating = max(rating_counts, key=rating_counts.get)
        else:
            consensus_rating = "N/A"
        
        avg_target = sum(target_prices) / len(target_prices) if target_prices else None
        
        return {
            "consensus_rating": consensus_rating,
            "target_price": avg_target,
            "recommendation_count": len(recommendations),
            "rating_distribution": rating_counts
        }

