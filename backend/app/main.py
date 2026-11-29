from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import create_tables
from app.scheduler import start_scheduler, stop_scheduler
from app.routers import (
    auth,
    backtest,
    calendar,
    learn,
    market,
    paper_trading,
    portfolio,
    replay,
    signals,
    stocks,
    trades,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        await create_tables()
    except Exception as exc:
        import logging
        logging.getLogger("quantedge").warning(
            "DB not available at startup (%s). Skipping table creation. "
            "Start PostgreSQL and restart the server to enable DB features.",
            exc,
        )
    start_scheduler()
    yield
    stop_scheduler()


app = FastAPI(title="QuantEdge Advisor API", version="2.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001", "http://localhost:3002", "http://localhost:3003"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/v1/auth", tags=["Auth"])
app.include_router(stocks.router, prefix="/v1/stocks", tags=["Stocks"])
app.include_router(signals.router, prefix="/v1/signals", tags=["Signals"])
app.include_router(portfolio.router, prefix="/v1/portfolio", tags=["Portfolio"])
app.include_router(trades.router, prefix="/v1/trades", tags=["Trades"])
app.include_router(backtest.router, prefix="/v1/backtest", tags=["Backtest"])
app.include_router(paper_trading.router, prefix="/v1/paper", tags=["Paper"])
app.include_router(market.router, prefix="/v1/market", tags=["Market"])
app.include_router(calendar.router, prefix="/v1/calendar", tags=["Calendar"])
app.include_router(learn.router, prefix="/v1/learn", tags=["Learn"])
app.include_router(replay.router, prefix="/v1/replay", tags=["Replay"])


@app.get("/v1/health")
async def health():
    return {"status": "ok", "version": "2.0.0"}

