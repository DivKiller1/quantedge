import pandas as pd
import numpy as np
from typing import List, Dict, Any
from app.data.finnhub_client import finnhub_client
from app.data.openmeteo_client import openmeteo_client
from app.data.coingecko_client import coingecko_client
from sqlalchemy.orm import Session
from app.models.fundamental import EpsSurprise, InsiderTransaction

async def compute_fundamental_features(symbol: str, target_date: str) -> Dict[str, float]:
    """
    Computes rigorous fundamental & macro features requested in v2.4 Spec.
    This runs asynchronously nightly for the trading universe.
    """
    features = {}
    
    # 1. EPS Surprise
    eps_data = finnhub_client.get_eps_surprises(symbol, limit=1)
    features['eps_surprise_last'] = eps_data[0]['surprise_pct'] if eps_data else 0.0
    
    # 2. Insider Net Buying (30d)
    insider_txns = finnhub_client.get_insider_transactions(symbol)
    net_buying = 0.0
    for txn in insider_txns:
        if txn['transaction_type'] == 'BUY':
            net_buying += txn['value']
        else:
            net_buying -= txn['value']
    features['insider_net_buying_30d'] = net_buying
    
    # 3. Analyst Consensus
    recs = finnhub_client.get_analyst_recommendations(symbol)
    features['analyst_consensus_score'] = recs['consensus_score'] if recs else 3.0
    
    # 4. OpenMeteo Macro
    weather = await openmeteo_client.get_weather_signals(target_date)
    if weather:
        features['monsoon_deficit_pct'] = weather['monsoon_deficit_pct']
        features['temp_anomaly_c'] = weather['temp_anomaly_c']
    else:
        features['monsoon_deficit_pct'] = 0.0
        features['temp_anomaly_c'] = 0.0
        
    # 5. CoinGecko Macro
    crypto = await coingecko_client.get_crypto_macro_signals()
    if crypto:
        features['btc_market_cap_change_24h'] = crypto['market_cap_change_24h']
        features['fear_greed_index'] = float(crypto['fear_greed_index'])
    else:
        features['btc_market_cap_change_24h'] = 0.0
        features['fear_greed_index'] = 50.0  # Neutral
        
    return features
