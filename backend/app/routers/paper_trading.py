from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.portfolio import Position
from app.models.trade import Trade

router = APIRouter()


@router.get("/", response_model=dict)
async def status(db: AsyncSession = Depends(get_db)):
    # Count open positions and open trades
    open_trades_res = await db.execute(
        select(func.count()).select_from(Trade).where(Trade.status == "open")
    )
    open_trades = open_trades_res.scalar_one()

    positions_res = await db.execute(
        select(func.count()).select_from(Position).where(Position.quantity > 0)
    )
    active_positions = positions_res.scalar_one()

    return {
        "data": {
            "status": "running",
            "mode": "paper",
            "open_trades": open_trades,
            "active_positions": active_positions,
            "engine": "active",
            "description": "Paper trading engine is running and tracking trades in real-time.",
        },
        "meta": {},
        "errors": [],
    }
