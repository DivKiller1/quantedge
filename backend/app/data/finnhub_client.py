import httpx
from datetime import datetime, date
from typing import Dict, Any, List, Optional
from loguru import logger
import finnhub

from app.config import settings

class FinnhubClient:
    def __init__(self):
        self.api_key = settings.finnhub_api_key
        self.enabled = settings.finnhub_enabled
        if self.enabled and self.api_key:
            self.client = finnhub.Client(api_key=self.api_key)
        else:
            self.client = None
            logger.warning("Finnhub API is disabled or API key is missing.")

    def get_eps_surprises(self, symbol: str, limit: int = 4) -> List[Dict[str, Any]]:
        if not self.client:
            return []
        try:
            res = self.client.company_earnings(symbol, limit=limit)
            # Finnhub returns dict like: [{'actual': 1.2, 'estimate': 1.1, 'period': '2023-09-30', 'symbol': 'AAPL'}]
            surprises = []
            for item in res:
                if item.get('actual') is not None and item.get('estimate') is not None:
                    est = item['estimate']
                    act = item['actual']
                    surprise_pct = ((act - est) / abs(est) * 100) if est != 0 else 0
                    surprises.append({
                        "announce_date": item.get('period'),
                        "estimated_eps": est,
                        "actual_eps": act,
                        "surprise_pct": surprise_pct
                    })
            return surprises
        except Exception as e:
            logger.error(f"Error fetching EPS for {symbol}: {e}")
            return []

    def get_insider_transactions(self, symbol: str) -> List[Dict[str, Any]]:
        if not self.client: return []
        try:
            # Default fetch for current year inside loop usually
            res = self.client.stock_insider_transactions(symbol)
            transactions = []
            for item in res.get('data', []):
                transactions.append({
                    "transaction_date": item.get('transactionDate'),
                    "insider_name": item.get('name'),
                    "transaction_type": 'BUY' if item.get('change', 0) > 0 else 'SELL',
                    "shares": abs(item.get('change', 0)),
                    "value": item.get('transactionPrice', 0) * abs(item.get('change', 0))
                })
            return transactions
        except Exception as e:
            logger.error(f"Error fetching insider transactions for {symbol}: {e}")
            return []

    def get_analyst_recommendations(self, symbol: str) -> Optional[Dict[str, Any]]:
        if not self.client: return None
        try:
            res = self.client.recommendation_trends(symbol)
            if res and len(res) > 0:
                latest = res[0]
                # Finnhub doesn't give a consensus score directly, we'll calculate a simple weighted one 1 (Strong Buy) to 5 (Strong Sell)
                total = latest.get('strongBuy', 0) + latest.get('buy', 0) + latest.get('hold', 0) + latest.get('sell', 0) + latest.get('strongSell', 0)
                score = 3.0
                if total > 0:
                    score = (1 * latest.get('strongBuy', 0) + 2 * latest.get('buy', 0) + 
                             3 * latest.get('hold', 0) + 4 * latest.get('sell', 0) + 5 * latest.get('strongSell', 0)) / total
                return {
                    "date": latest.get('period'),
                    "strong_buy": latest.get('strongBuy', 0),
                    "buy": latest.get('buy', 0),
                    "hold": latest.get('hold', 0),
                    "sell": latest.get('sell', 0),
                    "strong_sell": latest.get('strongSell', 0),
                    "consensus_score": round(score, 2)
                }
            return None
        except Exception as e:
            logger.error(f"Error fetching analyst recommendations for {symbol}: {e}")
            return None

finnhub_client = FinnhubClient()
