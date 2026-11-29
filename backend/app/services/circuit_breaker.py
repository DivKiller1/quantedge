import datetime
from enum import Enum
from loguru import logger

class TradingState(str, Enum):
    NORMAL = "NORMAL"
    WARNING = "WARNING"
    CAUTION = "CAUTION"
    HALT = "HALT"
    EMERGENCY = "EMERGENCY"

class CircuitBreaker:
    """
    Portfolio-level drawdown monitor based on v2.3 Spec.
    -3% Drawdown -> WARNING (Reduce exposure 25%)
    -5% Drawdown -> CAUTION (Reduce exposure 50%)
    -8% Drawdown -> HALT (Stop trading)
    -10% Drawdown -> EMERGENCY (Liquidate all)
    """
    def __init__(self):
        self.peak_equity = 100000.0 # Initial mock
        self.current_equity = 100000.0
        self.state = TradingState.NORMAL
        
    def update_equity(self, current_equity: float) -> TradingState:
        if current_equity > self.peak_equity:
            self.peak_equity = current_equity
            
        drawdown_pct = (self.peak_equity - current_equity) / self.peak_equity * 100
        
        prev_state = self.state
        if drawdown_pct >= 10.0:
            self.state = TradingState.EMERGENCY
        elif drawdown_pct >= 8.0:
            self.state = TradingState.HALT
        elif drawdown_pct >= 5.0:
            self.state = TradingState.CAUTION
        elif drawdown_pct >= 3.0:
            self.state = TradingState.WARNING
        else:
            self.state = TradingState.NORMAL
            
        if self.state != prev_state:
            logger.warning(f"CIRCUIT BREAKER STATE CHANGED: {prev_state} -> {self.state} (Drawdown: {drawdown_pct:.2f}%)")
            
        return self.state
        
    def get_exposure_multiplier(self) -> float:
        """ Returns the multiplier to apply to Kelly sizing """
        if self.state == TradingState.NORMAL: return 1.0
        elif self.state == TradingState.WARNING: return 0.75
        elif self.state == TradingState.CAUTION: return 0.50
        else: return 0.0 # HALT or EMERGENCY

circuit_breaker = CircuitBreaker()
