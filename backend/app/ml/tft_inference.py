import json
import httpx
import pandas as pd
import numpy as np
from loguru import logger
import base64
from app.config import settings

class TFTCloudInference:
    """
    Since TFT/N-HiTS models require >8GB RAM to load weights locally, 
    v2.4 specifies offloading training/heavy inference to cloud, 
    with a local fallback querying option.
    If cloud is unreachable, returns 0 priority weighting.
    """
    def __init__(self):
        self.cloud_endpoint = "https://tft.quantedge.internal/predict"
        self.enabled = False # Default off unless Cloud configured
        
    async def predict_remote(self, symbol: str, df: pd.DataFrame) -> pd.Series:
        predictions = pd.Series(0.0, index=df.index)
        if not self.enabled or df.empty:
            return predictions
            
        try:
            # Need strict schema matching. For this spec, just mock the call.
            payload = {
                "symbol": symbol,
                "latest_bar_time": df['bar_time'].max().isoformat() if 'bar_time' in df else "",
                # Avoid sending whole dataframe over wire, just context vectors if real
            }
            
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(self.cloud_endpoint, json=payload)
                if resp.status_code == 200:
                    data = resp.json()
                    # Assign the returned prediction scalar to the latest row
                    # In true online mode, this queries 1 row at a time anyway.
                    predictions.iloc[-1] = data.get('tft_prediction', 0.0)
                else:
                    logger.warning(f"TFT Cloud Inference returned {resp.status_code}")
                    
        except Exception as e:
            logger.error(f"TFT inference request failed: {e}")
            
        return predictions

tft_inference = TFTCloudInference()
