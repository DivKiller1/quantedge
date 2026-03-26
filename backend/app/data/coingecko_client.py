import httpx
from datetime import datetime
from loguru import logger
from typing import Dict, Any, Optional

from app.config import settings

class CoinGeckoClient:
    def __init__(self):
        self.enabled = settings.coingecko_enabled
        self.base_url = "https://api.coingecko.com/api/v3"

    async def get_crypto_macro_signals(self) -> Optional[Dict[str, Any]]:
        """
        Fetches global crypto macro signals (BTC dominance, Market Cap change)
        as an alternative risk-on/risk-off proxy for FII flows.
        """
        if not self.enabled:
            return None
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(f"{self.base_url}/global")
                response.raise_for_status()
                data = response.json().get('data', {})
                
                btc_dominance = data.get('market_cap_percentage', {}).get('btc', 0.0)
                market_cap_change_24h = data.get('market_cap_change_percentage_24h_usd', 0.0)
                
                # CoinGecko doesn't provide Fear & Greed directly natively on the free API, 
                # so we will use alternative.me's free API for Fear & Greed.
                fear_greed_resp = await client.get("https://api.alternative.me/fng/")
                fear_greed_index = 50 # Default Neutral
                if fear_greed_resp.status_code == 200:
                    fng_data = fear_greed_resp.json().get('data', [])
                    if len(fng_data) > 0:
                        fear_greed_index = int(fng_data[0].get('value', 50))

                return {
                    "date": datetime.utcnow().date().isoformat(),
                    "btc_dominance_pct": round(btc_dominance, 2),
                    "fear_greed_index": fear_greed_index,
                    "market_cap_change_24h": round(market_cap_change_24h, 4)
                }

        except Exception as e:
            logger.error(f"Error fetching Crypto Macro signals: {e}")
            return None

coingecko_client = CoinGeckoClient()
