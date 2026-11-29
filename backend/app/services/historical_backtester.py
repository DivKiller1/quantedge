from __future__ import annotations

from dataclasses import dataclass
from math import sqrt
from statistics import mean, pstdev
from typing import Iterable, Sequence


@dataclass(frozen=True, slots=True)
class Bar:
    time: str
    close: float


@dataclass(frozen=True, slots=True)
class BacktestConfig:
    initial_cash: float = 10_000.0
    fee_bps: float = 5.0
    slippage_bps: float = 2.0
    fast_window: int = 20
    slow_window: int = 50


class HistoricalBacktester:
    """Deterministic bar backtester used by V1 while the Rust simulator is built.

    It intentionally supports a small strategy set with honest results rather than
    returning fabricated metrics. Future Rust engines can implement this contract.
    """

    SUPPORTED = {"buy_hold", "sma_cross"}

    def run(self, bars: Sequence[Bar], strategy: str, config: BacktestConfig) -> dict:
        if strategy not in self.SUPPORTED:
            raise ValueError(f"Unsupported V1 strategy '{strategy}'. Supported: {sorted(self.SUPPORTED)}")
        if len(bars) < 2:
            raise ValueError("At least two price bars are required")
        closes = [float(b.close) for b in bars]
        if any(x <= 0 for x in closes):
            raise ValueError("Close prices must be positive")

        positions = self._positions(closes, strategy, config)
        returns = [closes[i] / closes[i - 1] - 1.0 for i in range(1, len(closes))]
        turnover = [abs(positions[i] - positions[i - 1]) for i in range(1, len(positions))]
        one_way_cost = (config.fee_bps + config.slippage_bps) / 10_000.0
        strategy_returns = [positions[i - 1] * returns[i - 1] - turnover[i - 1] * one_way_cost for i in range(1, len(closes))]

        equity = [config.initial_cash]
        for r in strategy_returns:
            equity.append(equity[-1] * (1.0 + r))

        total_return = equity[-1] / equity[0] - 1.0
        peak = equity[0]
        max_dd = 0.0
        for value in equity:
            peak = max(peak, value)
            max_dd = min(max_dd, value / peak - 1.0)

        sigma = pstdev(strategy_returns) if len(strategy_returns) > 1 else 0.0
        sharpe = (mean(strategy_returns) / sigma * sqrt(252.0)) if sigma > 0 else 0.0
        active = [r for r, p in zip(strategy_returns, positions[:-1]) if p != 0]
        wins = sum(1 for r in active if r > 0)
        entries = sum(1 for i in range(1, len(positions)) if positions[i] > positions[i - 1])

        return {
            "engine": "python-v1-deterministic",
            "strategy": strategy,
            "bars_count": len(bars),
            "total_return_pct": round(total_return * 100, 4),
            "sharpe_ratio": round(sharpe, 4),
            "max_drawdown_pct": round(max_dd * 100, 4),
            "win_rate": round(wins / len(active), 4) if active else 0.0,
            "trades_count": entries,
            "cost_assumptions": {"fee_bps": config.fee_bps, "slippage_bps": config.slippage_bps},
            "equity_curve": [round(x, 4) for x in equity],
        }

    @staticmethod
    def _positions(closes: Sequence[float], strategy: str, config: BacktestConfig) -> list[float]:
        if strategy == "buy_hold":
            return [1.0] * len(closes)
        if config.fast_window <= 0 or config.slow_window <= config.fast_window:
            raise ValueError("sma_cross requires 0 < fast_window < slow_window")
        positions: list[float] = []
        for i in range(len(closes)):
            if i + 1 < config.slow_window:
                positions.append(0.0)
                continue
            fast = mean(closes[i + 1 - config.fast_window : i + 1])
            slow = mean(closes[i + 1 - config.slow_window : i + 1])
            positions.append(1.0 if fast > slow else 0.0)
        return positions
