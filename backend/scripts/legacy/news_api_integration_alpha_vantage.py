import os

import requests
from dotenv import load_dotenv

load_dotenv()


class NewsAPIClient:
    def __init__(self):
        self.base_url = "https://www.alphavantage.co/query"
        self.api_key = os.getenv("ALPHA_VANTAGE_API_KEY", "")

    def fetch_news_sentiment(
        self,
        tickers=None,
        topics=None,
        time_from=None,
        time_to=None,
        sort="LATEST",
        limit=50,
    ):
        params = {
            "function": "NEWS_SENTIMENT",
            "apikey": self.api_key,
            "sort": sort,
            "limit": limit,
        }

        if tickers:
            params["tickers"] = tickers
        if topics:
            params["topics"] = topics
        if time_from:
            params["time_from"] = time_from
        if time_to:
            params["time_to"] = time_to

        try:
            response = requests.get(self.base_url, params=params, timeout=30)
            data = response.json()
            if "Note" in data:
                return None
            return data
        except Exception:
            return None

