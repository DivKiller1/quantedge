import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from loguru import logger

def calculate_ic(predictions: np.ndarray, targets: np.ndarray) -> float:
    """
    Calculates the Information Coefficient (Spearman Rank Correlation)
    between model predictions and actual forward returns.
    """
    if len(predictions) < 2 or len(targets) < 2:
        return 0.0
    ic, _ = spearmanr(predictions, targets)
    return float(ic) if not np.isnan(ic) else 0.0

def benjamini_hochberg_fdr(p_values: np.ndarray, alpha: float = 0.05) -> np.ndarray:
    """
    Applies the Benjamini-Hochberg False Discovery Rate correction
    to a set of p-values (e.g. from multiple features' IC tests).
    Returns boolean array of accepted hypotheses.
    """
    n = len(p_values)
    sorted_indices = np.argsort(p_values)
    sorted_p_values = p_values[sorted_indices]
    
    # Calculate BH critical values: (i/m) * Q
    critical_values = (np.arange(1, n + 1) / n) * alpha
    
    # Find the largest p-value that is less than its critical value
    valid = sorted_p_values <= critical_values
    if not np.any(valid):
        return np.zeros(n, dtype=bool)
        
    k = np.max(np.where(valid)[0])
    
    # All hypotheses with p-values <= the largest valid p-value are rejected (i.e., feature is significant)
    threshold = sorted_p_values[k]
    return p_values <= threshold

class ICValidator:
    def __init__(self, window_size: int = 252):
        self.window_size = window_size
        
    def validate_features(self, df: pd.DataFrame, target_col: str = 'target', signal_cols: list = None) -> dict:
        """
        Validates cross-sectional IC for a list of signals against the target.
        Applies FDR correction to avoid data mining bias.
        """
        if signal_cols is None:
            signal_cols = [c for c in df.columns if c not in ['symbol', 'bar_time', target_col]]
            
        results = {}
        p_values = []
        ics = []
        valid_cols = []
        
        for col in signal_cols:
            if df[col].isnull().all() or df[target_col].isnull().all():
                continue
                
            mask = ~df[col].isnull() & ~df[target_col].isnull()
            if mask.sum() < 30: continue # Minimum sample size
            
            ic, p_val = spearmanr(df.loc[mask, col], df.loc[mask, target_col])
            if not np.isnan(ic):
                ics.append(ic)
                p_values.append(p_val)
                valid_cols.append(col)
                
        if not valid_cols:
            return {}
            
        p_values = np.array(p_values)
        significant_mask = benjamini_hochberg_fdr(p_values, alpha=0.05)
        
        for idx, col in enumerate(valid_cols):
            results[col] = {
                'ic': float(ics[idx]),
                'p_value': float(p_values[idx]),
                'significant_fdr': bool(significant_mask[idx])
            }
            
        logger.info(f"IC Validation checked {len(valid_cols)} features. {significant_mask.sum()} passed FDR.")
        return results

ic_validator = ICValidator()
