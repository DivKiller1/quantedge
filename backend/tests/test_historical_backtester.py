import unittest
from app.services.historical_backtester import Bar, BacktestConfig, HistoricalBacktester


class BacktesterTests(unittest.TestCase):
    def setUp(self):
        self.engine = HistoricalBacktester()
        self.bars = [Bar(str(i), 100 + i) for i in range(80)]

    def test_buy_hold_is_deterministic(self):
        cfg = BacktestConfig(fee_bps=0, slippage_bps=0)
        a = self.engine.run(self.bars, "buy_hold", cfg)
        b = self.engine.run(self.bars, "buy_hold", cfg)
        self.assertEqual(a, b)
        self.assertGreater(a["total_return_pct"], 0)

    def test_sma_cross_runs(self):
        result = self.engine.run(self.bars, "sma_cross", BacktestConfig(fast_window=5, slow_window=20))
        self.assertEqual(result["engine"], "python-v1-deterministic")

    def test_unknown_strategy_fails(self):
        with self.assertRaises(ValueError):
            self.engine.run(self.bars, "magic_ai", BacktestConfig())


if __name__ == "__main__":
    unittest.main()
