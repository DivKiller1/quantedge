from typing import List, Dict
import numpy as np
from scipy.stats import ks_2samp
from loguru import logger

class ModelMonitor:
    """
    Monitors inference vs validation statistics to capture decay:
    1. IC Drift
    2. Feature Distribution Drift (KS Test)
    3. Win-rate Decay
    """
    def __init__(self):
        # We store moving windows in Redis / DB typically.
        # This is a mock implementation for the service logic.
        self.baseline_features = {} # Dict of feature arrays from training
        self.live_features = {}     # Dict of feature arrays from last 14 days
        
        self.historical_ic = []
        self.live_win_rate = []
        
    def check_feature_drift(self, feature_name: str, p_value_threshold: float = 0.05) -> bool:
        """
        Uses Kolmogorov-Smirnov Test to check if live distribution differs from training.
        """
        if feature_name not in self.baseline_features or feature_name not in self.live_features:
            return False
            
        base = self.baseline_features[feature_name]
        live = self.live_features[feature_name]
        
        if len(base) < 30 or len(live) < 30:
            return False
            
        stat, p_value = ks_2samp(base, live)
        is_drifting = p_value < p_value_threshold
        
        if is_drifting:
            logger.warning(f"Feature Drift Detected: {feature_name} (p-value: {p_value:.4f})")
            
        return is_drifting

    def check_ic_decay(self, recent_ic: float, baseline_ic_mean: float, baseline_ic_std: float) -> bool:
        """
        If recent IC drops below 2-sigma of historical IC, flag for retraining.
        """
        lower_bound = baseline_ic_mean - (2 * baseline_ic_std)
        if recent_ic < lower_bound:
            logger.warning(f"IC Decay Detected: {recent_ic:.4f} < {lower_bound:.4f}")
            return True
        return False
        
    def check_win_rate_decay(self, recent_win_rate: float, expected_win_rate: float = 0.53) -> bool:
        """
        Detect edge erosion.
        """
        if recent_win_rate < (expected_win_rate * 0.9): 
            logger.warning(f"Win Rate Decay Detected: {recent_win_rate:.2%} (Expected: {expected_win_rate:.2%})")
            return True
        return False

model_monitor = ModelMonitor()
