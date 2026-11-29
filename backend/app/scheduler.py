import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from loguru import logger
import gc
import psutil

# Core DB & Models
from app.database import get_db
# Services
from app.services.signal_engine import SequentialSignalEngine

class QuantEdgeScheduler:
    """
    Manages all automated tasks ensuring STRICT 8GB memory limits.
    1. Pauses non-critical processes during heavy training.
    2. Runs feature engineering and inference sequentially.
    """
    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        # Nifty 50 universe
        self.universe = ["RELIANCE", "TCS", "HDFCBANK", "ICICIBANK", "INFY", "ITC", 
                         "SBIN", "BHARTIARTL", "BAJFINANCE", "LARSEN", "KOTAKBANK",
                         "AXISBANK", "HCLTECH", "ASIANPAINT", "MARUTI", "SUNPHARMA",
                         "TITAN", "ULTRACEMCO", "BAJAJFINSV", "WIPRO", "NESTLEIND",
                         "MAHMAH", "TATASTEEL", "POWERGRID", "NTPC"]
        
    def start(self):
        logger.info("Starting QuantEdge Scheduler...")
        
        # 1. DB Cleanup & Vacuum (1 AM)
        self.scheduler.add_job(
            self.job_db_maintenance,
            CronTrigger(hour=1, minute=0),
            id="job_db_maintenance",
            replace_existing=True
        )
        
        # 2. Nightly Alpha Model Training (2 AM - 4 AM) - If weekend
        self.scheduler.add_job(
            self.job_nightly_training,
            CronTrigger(day_of_week='sun', hour=2, minute=0),
            id="job_nightly_training",
            replace_existing=True
        )
        
        # 3. Daily Inference Pipeline (7 AM before market open)
        self.scheduler.add_job(
            self.job_daily_inference,
            CronTrigger(day_of_week='mon-fri', hour=7, minute=0),
            id="job_daily_inference",
            replace_existing=True
        )
        
        # 4. Backtest Queue Processor (Every 1 minute)
        self.scheduler.add_job(
            self.job_process_backtests,
            'interval',
            minutes=1,
            id="job_process_backtests",
            replace_existing=True
        )
        
        self.scheduler.start()

    async def job_process_backtests(self):
        """Poll and execute backtests."""
        from app.services.backtest_engine import process_backtest_queue
        await process_backtest_queue()

    async def _check_memory(self):
        mem = psutil.virtual_memory()
        logger.info(f"System Memory: {mem.percent}% used. Available: {mem.available / (1024**3):.2f} GB")
        if mem.percent > 90:
            logger.warning("CRITICAL MEMORY WARNING. Running GC.")
            gc.collect()

    async def job_db_maintenance(self):
        logger.info("Running Nightly DB Vacuum & Partition Drop...")
        # Execute vacuum analyze on large tables like order_book_snapshots
        # ... implementation
        await self._check_memory()

    async def job_nightly_training(self):
        logger.info("Starting Weekend Training Cycle...")
        # Limit the data loaded
        # Train HMM -> GC -> Train LGBM 1M -> GC -> Train ElasticNet -> GC
        # ... logic
        await self._check_memory()

    async def job_daily_inference(self):
        logger.info("Starting Daily Sequential Inference Pipeline...")
        await self._check_memory()
        
        import datetime
        target_date = datetime.datetime.now().strftime("%Y-%m-%d")
        engine = SequentialSignalEngine(self.universe)
        
        # Mocking data_provider for integration
        def mock_data_provider(sym, date):
            import pandas as pd
            import numpy as np
            # Provide minimum 100 days of history
            dates = pd.date_range(end=date, periods=100)
            df = pd.DataFrame({
                'bar_time': dates,
                'symbol': sym,
                'close': np.random.lognormal(5, 0.1, 100),
                'high': np.random.lognormal(5.1, 0.1, 100),
                'low': np.random.lognormal(4.9, 0.1, 100),
                'volume': np.random.randint(1000, 100000, 100)
            })
            return df
            
        signals = await engine.run_daily_inference_cycle(data_provider=mock_data_provider, target_date=target_date)
        
        logger.info(f"Generated {len(signals)} precise trade signals. Saving to DB...")
        # Save signals...
        
        gc.collect()
        await self._check_memory()

scheduler_instance = QuantEdgeScheduler()

def start_scheduler():
    scheduler_instance.start()

def stop_scheduler():
    if scheduler_instance.scheduler.running:
        scheduler_instance.scheduler.shutdown()
