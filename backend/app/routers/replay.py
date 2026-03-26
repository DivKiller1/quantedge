from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.backtest import BacktestRun

router = APIRouter()


@router.get("/", response_model=dict)
async def replay_home(db: AsyncSession = Depends(get_db)):
    # Replay sessions are backed by backtest runs with a replay flag in config
    res = await db.execute(
        select(BacktestRun)
        .where(BacktestRun.config["mode"].astext == "replay")
        .order_by(BacktestRun.created_at.desc())
        .limit(20)
    )
    sessions = res.scalars().all()

    session_list = [
        {
            "id": r.id,
            "created_at": r.created_at.isoformat(),
            "status": r.status,
            "strategy": r.config.get("strategy", "replay"),
            "start_date": r.config.get("start_date"),
            "end_date": r.config.get("end_date"),
            "symbols": r.config.get("symbols", []),
        }
        for r in sessions
    ]

    return {
        "data": {
            "status": "available",
            "sessions": session_list,
            "total_sessions": len(session_list),
            "description": "Step through historical price action bar-by-bar. Create a replay session via POST /v1/backtest/run with mode=replay.",
        },
        "meta": {},
        "errors": [],
    }
