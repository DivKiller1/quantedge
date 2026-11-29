import asyncio
from datetime import datetime, timezone

from sqlalchemy import select

from app.database import AsyncSessionLocal
from app.models.backtest import BacktestRun
from app.models.price_bar import PriceBar
from app.services.historical_backtester import Bar, BacktestConfig, HistoricalBacktester


async def _load_bars(db, symbol: str, start_date: str, end_date: str) -> list[Bar]:
    start = datetime.fromisoformat(start_date).replace(tzinfo=timezone.utc) if "T" not in start_date else datetime.fromisoformat(start_date)
    end = datetime.fromisoformat(end_date).replace(tzinfo=timezone.utc) if "T" not in end_date else datetime.fromisoformat(end_date)
    result = await db.execute(
        select(PriceBar)
        .where(PriceBar.symbol == symbol, PriceBar.bar_time >= start, PriceBar.bar_time <= end)
        .order_by(PriceBar.bar_time.asc())
    )
    return [Bar(time=row.bar_time.isoformat(), close=float(row.close)) for row in result.scalars().all() if row.close is not None]


async def process_backtest_queue():
    """Process one queued backtest using stored historical bars; never fabricate metrics."""
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(BacktestRun).where(BacktestRun.status == "queued").limit(1))
        run = result.scalar_one_or_none()
        if not run:
            return

        run.status = "running"
        await db.commit()
        await db.refresh(run)

        try:
            config = run.config or {}
            symbols = config.get("symbols") or []
            if len(symbols) != 1:
                raise ValueError("V1 deterministic backtester currently requires exactly one symbol")
            params = config.get("params") or {}
            bars = await _load_bars(db, symbols[0], config["start_date"], config["end_date"])
            bt_config = BacktestConfig(
                initial_cash=float(params.get("initial_cash", 10_000.0)),
                fee_bps=float(params.get("fee_bps", 5.0)),
                slippage_bps=float(params.get("slippage_bps", 2.0)),
                fast_window=int(params.get("fast_window", 20)),
                slow_window=int(params.get("slow_window", 50)),
            )
            run.result = HistoricalBacktester().run(bars, config["strategy"], bt_config)
            run.result["symbol"] = symbols[0]
            run.status = "completed"
            run.error = None
        except Exception as exc:
            run.status = "failed"
            run.error = {"message": str(exc), "engine": "python-v1-deterministic"}
        await db.commit()


async def run_backtest_engine():
    while True:
        try:
            await process_backtest_queue()
        except Exception as exc:
            print(f"Backtest Engine Error: {exc}")
        await asyncio.sleep(10)
