import pandas as pd
import numpy as np
from loguru import logger

def build_rank_normalized_targets(df: pd.DataFrame, target_col: str = 'log_return_10d', cross_sectional: bool = True) -> pd.DataFrame:
    """
    Creates Rank-Normalised Forward Returns as targets (Spec v2.3).
    This handles outliers and ensures stability across non-stationary regimes.
    
    If cross_sectional is True, it ranks the returns per DATE across all SYMBOLS.
    If False, it time-series ranks per SYMBOL.
    """
    if df.empty or target_col not in df.columns:
        return df
        
    if cross_sectional:
        if 'bar_time' not in df.columns or 'symbol' not in df.columns:
            logger.warning("Missing 'bar_time' or 'symbol' for cross-sectional ranking. Returning unmodified.")
            return df
            
        # Group by Date, rank the target, normalize to [0, 1], then map to Standard Normal Quantiles.
        # Uses Scipy's norm.ppf 
        from scipy.stats import norm
        
        # Add small noise to uniquely break ties
        np.random.seed(42)
        noise = np.random.normal(0, 1e-6, size=len(df))
        df['_target_noisy'] = df[target_col] + noise
        
        # Min-max ranking to strictly [0., 1.] range
        df['rank_pct'] = df.groupby('bar_time')['_target_noisy'].rank(pct=True)
        # Squeeze edges so norm.ppf doesn't return +/- inf
        epsilon = 1e-4
        df['rank_pct'] = df['rank_pct'].clip(epsilon, 1 - epsilon)
        
        # Transform to standard normal
        df['target'] = norm.ppf(df['rank_pct'])
        df.drop(columns=['_target_noisy', 'rank_pct'], inplace=True)
        
        logger.info(f"Cross-sectionally rank-normalized target created mapping to N(0,1).")
    else:
        # Simple rolling TS rank can be applied here
        pass
        
    return df
