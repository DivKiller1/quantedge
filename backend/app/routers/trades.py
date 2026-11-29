from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.portfolio import Portfolio, Position
from app.models.trade import Trade, TradePostmortem
from app.routers.portfolio import _get_or_create_default
from app.schemas.trade import TradeCreate, TradeOut, PostmortemOut

router = APIRouter()


@router.post("/", response_model=dict, status_code=201)
async def create_trade(body: TradeCreate, db: AsyncSession = Depends(get_db)):
    # Resolve portfolio
    if body.portfolio_id:
        res = await db.execute(select(Portfolio).where(Portfolio.id == body.portfolio_id))
        portfolio = res.scalar_one_or_none()
        if not portfolio:
            raise HTTPException(status_code=404, detail="Portfolio not found")
    else:
        portfolio = await _get_or_create_default(db)

    trade = Trade(
        portfolio_id=portfolio.id,
        symbol=body.symbol.upper(),
        direction=body.direction.upper(),
        entry_date=datetime.now(timezone.utc),
        entry_price=body.entry_price,
        quantity=body.quantity,
        stop_loss_entry=body.stop_loss_entry,
        target_entry=body.target_entry,
        horizon=body.horizon,
        notes=body.notes,
        status="open",
        created_at=datetime.now(timezone.utc),
    )
    db.add(trade)

    # Upsert position: update avg_price + quantity
    pos_res = await db.execute(
        select(Position).where(
            Position.portfolio_id == portfolio.id,
            Position.symbol == trade.symbol,
        )
    )
    position = pos_res.scalar_one_or_none()
    if position:
        if body.direction.upper() == "LONG":
            total_cost = float(position.avg_price or 0) * position.quantity + body.entry_price * body.quantity
            position.quantity += body.quantity
            position.avg_price = total_cost / position.quantity if position.quantity else body.entry_price
        else:  # SHORT — reduce quantity
            position.quantity = max(0, position.quantity - body.quantity)
    else:
        position = Position(
            portfolio_id=portfolio.id,
            symbol=trade.symbol,
            quantity=body.quantity if body.direction.upper() == "LONG" else 0,
            avg_price=body.entry_price,
        )
        db.add(position)

    await db.commit()
    await db.refresh(trade)
    return {
        "data": TradeOut.model_validate(trade).model_dump(mode="json"),
        "meta": {},
        "errors": [],
    }


@router.get("/", response_model=dict)
async def list_trades(
    page: int = 1,
    per_page: int = 50,
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    portfolio = await _get_or_create_default(db)
    q = select(Trade).where(Trade.portfolio_id == portfolio.id)
    if status:
        q = q.where(Trade.status == status)

    total_res = await db.execute(select(func.count()).select_from(q.subquery()))
    total = total_res.scalar_one()

    q = q.order_by(Trade.entry_date.desc()).offset((page - 1) * per_page).limit(per_page)
    result = await db.execute(q)
    trades = result.scalars().all()
    return {
        "data": [TradeOut.model_validate(t).model_dump(mode="json") for t in trades],
        "meta": {"page": page, "per_page": per_page, "total": total},
        "errors": [],
    }


@router.get("/{trade_id}/postmortem", response_model=dict)
async def get_postmortem(trade_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(TradePostmortem).where(TradePostmortem.trade_id == trade_id)
    )
    pm = result.scalar_one_or_none()
    if pm is None:
        return {
            "data": None,
            "meta": {"trade_id": trade_id},
            "errors": [{"message": "Postmortem not yet generated. Close the trade and the scheduler will auto-generate it."}],
        }
    return {
        "data": PostmortemOut.model_validate(pm).model_dump(mode="json"),
        "meta": {"trade_id": trade_id},
        "errors": [],
    }
