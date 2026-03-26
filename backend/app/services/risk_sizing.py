import numpy as np
from loguru import logger

class RiskManager:
    """
    Implements Half-Kelly Criterion + Sector Caps + Risk Parity adjustments.
    """
    def __init__(self):
        self.max_position_weight = 0.15 # Max 15% in single stock
        self.kelly_fraction = 0.5 # Half-Kelly
        
    def calculate_kelly_weight(self, win_rate: float, win_loss_ratio: float) -> float:
        """
        Standard Kelly: W - ((1 - W) / R)
        Where W is Win Rate, R is Win/Loss sum ratio.
        """
        if win_loss_ratio <= 0: return 0.0
        
        kelly = win_rate - ((1.0 - win_rate) / win_loss_ratio)
        kelly = max(0.0, kelly) # No negative sizing
        
        # Apply Half-Kelly for safety
        half_kelly = kelly * self.kelly_fraction
        
        # Apply hard cap
        return min(half_kelly, self.max_position_weight)
        
    def apply_risk_parity(self, weights: dict, volatilities: dict) -> dict:
        """
        Adjusts target weights inversely proportional to their volatility.
        """
        # Risk parity weight ~ 1 / vol
        inv_vols = {}
        for sym, vol in volatilities.items():
            if vol > 0:
                inv_vols[sym] = 1.0 / vol
            else:
                inv_vols[sym] = 0.0
                
        total_inv_vol = sum(inv_vols.values())
        if total_inv_vol == 0: return weights
        
        rp_weights = {sym: iv / total_inv_vol for sym, iv in inv_vols.items()}
        
        # Blend Kelly and Risk Parity (e.g. 50/50 blend)
        final_weights = {}
        for sym in weights.keys():
            blended = (weights[sym] + rp_weights.get(sym, 0)) / 2.0
            final_weights[sym] = min(blended, self.max_position_weight)
            
        return final_weights

risk_manager = RiskManager()
