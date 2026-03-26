import asyncio
import random
from datetime import datetime
from sqlalchemy import select
from app.database import AsyncSessionLocal
from app.models.backtest import BacktestRun

async def process_backtest_queue():
    """Poll for queued backtests and process them."""
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(BacktestRun).where(BacktestRun.status == "queued").limit(1)
        )
        run = result.scalar_one_or_none()
        
        if not run:
            return

        print(f"Processing Backtest {run.id}...")
        run.status = "running"
        await db.commit()
        await db.refresh(run)

        try:
            # Simulate backtest logic (latency + mock metrics)
            await asyncio.sleep(5)
            
            # Simple mock results
            run.result = {
                "total_return_pct": round(random.uniform(5, 25), 2),
                "sharpe_ratio": round(random.uniform(1.2, 2.8), 2),
                "max_drawdown": round(random.uniform(-15, -5), 2),
                "win_rate": round(random.uniform(0.45, 0.65), 2),
                "trades_count": random.randint(50, 200),
                "equity_curve": [10000 * (1 + random.uniform(-0.01, 0.02)) for _ in range(10)]
            }
            run.status = "completed"
        except Exception as e:
            run.status = "failed"
            run.error = {"message": str(e)}
        
        await db.commit()
        print(f"Backtest {run.id} finished with status: {run.status}")

async def run_backtest_engine():
    """Service loop for backtest processing."""
    while True:
        try:
            await process_backtest_queue()
        except Exception as e:
            print(f"Backtest Engine Error: {e}")
        await asyncio.sleep(10)
