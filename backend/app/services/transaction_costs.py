from loguru import logger

class TransactionCostModel:
    def __init__(self):
        # Precise NSE Costs as of typical discount broker (e.g., Zerodha)
        self.brokerage_pct = 0.0003 # 0.03% or Rs 20
        self.stt_pct = 0.001 # 0.1% on delivery, 0.025% on intraday. Using avg hybrid ~ 0.05% per trade => 0.1% RT
        self.exchange_txn_charge_pct = 0.0000345 # NSE charge
        self.sebi_charges_pct = 0.000001
        self.stamp_duty_pct = 0.00015
        
        # Fixed slippage assumption for liquid NIFTY 50 based on average spread
        self.base_spread_bps = 2.0 

    def estimate_round_trip_cost_bps(self, is_intraday: bool = False, volume_participation_pct: float = 0.01) -> float:
        """
        Estimates total round trip transaction cost & market impact in basis points.
        """
        # Regulatory + Brokerage
        if is_intraday:
            # Intraday STT is 0.025% on sell side only
            stt = 0.00025
        else:
            # Delivery STT is 0.1% on buy and sell
            stt = 0.002
            
        total_tax_brokerage = (self.brokerage_pct * 2) + stt + (self.exchange_txn_charge_pct * 2) + \
                              (self.sebi_charges_pct * 2) + self.stamp_duty_pct
                              
        total_tax_bps = total_tax_brokerage * 10000
        
        # Market Impact / Slippage (Square Root Law of Market Impact)
        # Impact = config * volatility * sqrt(order_size / ADV)
        # For simplicity, standard spread + slippage based on participation
        slippage_bps = self.base_spread_bps + (volume_participation_pct * 100 * 0.5)
        
        round_trip_bps = total_tax_bps + (slippage_bps * 2)
        return round_trip_bps

txn_cost_model = TransactionCostModel()
