import pandas as pd
import numpy as np
import gc
from typing import List
from loguru import logger

from app.services.feature_engine import feature_engine
from app.ml.lgbm_model import lgbm_10d, lgbm_1m
from app.ml.elasticnet_model import elasticnet_3m, elasticnet_1y
from app.ml.hmm_model import hmm_model
from app.ml.tft_inference import tft_inference

class SequentialSignalEngine:
    """
    Core Inference Engine explicitly built for 8GB overall limits.
    Processes stocks SEQUENTIALLY rather than in memory-heavy batches.
    Forces aggressive Python GC after each inference block.
    """
    def __init__(self, symbols: List[str]):
        self.symbols = symbols
        self.features_drop_cols = ['symbol', 'bar_time', 'target'] # columns not for ML prediction
        
    async def run_daily_inference_cycle(self, data_provider, target_date: str) -> pd.DataFrame:
        """
        data_provider is a callable/reference that fetches OHLCV from DB.
        """
        all_signals = []
        
        for symbol in self.symbols:
            logger.info(f"Processing inference for {symbol}...")
            # 1. Fetch raw data (limit to recent context size, e.g. 1 year max for inference)
            raw_df = data_provider(symbol, target_date)
            if raw_df.empty: continue
            
            # 2. Build 71 Features
            df_feat = await feature_engine.compute_all(symbol, raw_df, target_date)
            
            # 3. Create prediction mask
            ml_cols = [c for c in df_feat.columns if c not in self.features_drop_cols]
            X = df_feat[ml_cols]
            
            # 4. HMM Regime
            regimes = hmm_model.predict_regime(df_feat)
            
            # 5. Core Model Predictions (only on latest row)
            X_latest = X.iloc[[-1]]
            
            pred_10d = lgbm_10d.predict(X_latest)[0]
            pred_1m  = lgbm_1m.predict(X_latest)[0]
            pred_3m  = elasticnet_3m.predict(X_latest)[0]
            pred_1y  = elasticnet_1y.predict(X_latest)[0]
            
            # Cloud Fallback (0.0 if disabled)
            pred_tft = await tft_inference.predict_remote(symbol, raw_df)
            val_tft = pred_tft.iloc[-1]
            
            # Compile Signal Row
            signal_block = {
                "symbol": symbol,
                "timestamp": df_feat['bar_time'].max() if 'bar_time' in df_feat else target_date,
                "regime": regimes.iloc[-1],
                "pred_10d": pred_10d,
                "pred_1m": pred_1m,
                "pred_3m": pred_3m,
                "pred_1y": pred_1y,
                "pred_tft": val_tft,
                # Simple ensemble (mean of tree-based vs ridge-based anchoring)
                # In real life, risk parity blended
                "blended_signal": (pred_10d * 0.4) + (pred_1m * 0.3) + (pred_3m * 0.2) + (pred_1y * 0.1)
            }
            all_signals.append(signal_block)
            
            # Strict Memory release
            del raw_df
            del df_feat
            del X
            del X_latest
            gc.collect()
            
        logger.info("Daily Sequential Inference Cycle Completed.")
        return pd.DataFrame(all_signals)

# Usage: engine = SequentialSignalEngine(universe_list)
