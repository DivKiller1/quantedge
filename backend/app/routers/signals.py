from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func, and_, outerjoin
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.prediction import Prediction
from app.models.stock import Stock
from app.schemas.signal import SignalOut

router = APIRouter()


def _row_to_signal(pred: Prediction, stock: Optional[Stock] = None) -> dict:
    out = SignalOut.model_validate(pred).model_dump()
    if stock:
        out["company_name"] = stock.company_name
        out["sector"] = stock.sector
    return out


@router.get("/ranked", response_model=dict)
async def get_ranked_signals(
    horizon: str = Query("10d", pattern="^(10d|1m|3m|1y)$"),
    min_confidence: float = Query(0.50, ge=0.0, le=1.0),
    sector: Optional[str] = None,
    signal_type: Optional[str] = None,
    page: int = 1,
    per_page: int = 50,
    db: AsyncSession = Depends(get_db),
):
    # Get the latest generated_at per symbol+horizon
    latest_subq = (
        select(
            Prediction.symbol,
            func.max(Prediction.generated_at).label("max_gen"),
        )
        .where(Prediction.horizon == horizon)
        .group_by(Prediction.symbol)
        .subquery()
    )

    q = (
        select(Prediction, Stock)
        .outerjoin(Stock, Stock.symbol == Prediction.symbol)
        .join(
            latest_subq,
            and_(
                latest_subq.c.symbol == Prediction.symbol,
                latest_subq.c.max_gen == Prediction.generated_at,
            ),
        )
        .where(
            Prediction.horizon == horizon,
            Prediction.confidence >= min_confidence,
        )
    )

    if sector:
        q = q.where(Stock.sector.ilike(f"%{sector}%"))
    if signal_type == "BUY":
        q = q.where(Prediction.signal > 0.1)
    elif signal_type == "SELL":
        q = q.where(Prediction.signal < -0.1)

    # Count
    total_res = await db.execute(select(func.count()).select_from(q.subquery()))
    total = total_res.scalar_one()

    # Sort by confidence DESC
    q = q.order_by(Prediction.confidence.desc()).offset((page - 1) * per_page).limit(per_page)
    result = await db.execute(q)
    rows = result.all()

    data = [_row_to_signal(pred, stock) for pred, stock in rows]

    return {
        "data": data,
        "meta": {
            "horizon": horizon,
            "min_confidence": min_confidence,
            "sector": sector,
            "signal_type": signal_type,
            "page": page,
            "per_page": per_page,
            "total": total,
        },
        "errors": [],
    }


@router.get("/top-buys", response_model=dict)
async def get_top_buys(
    horizon: str = "10d",
    limit: int = 10,
    db: AsyncSession = Depends(get_db),
):
    latest_subq = (
        select(Prediction.symbol, func.max(Prediction.generated_at).label("max_gen"))
        .where(Prediction.horizon == horizon)
        .group_by(Prediction.symbol)
        .subquery()
    )
    q = (
        select(Prediction, Stock)
        .outerjoin(Stock, Stock.symbol == Prediction.symbol)
        .join(
            latest_subq,
            and_(
                latest_subq.c.symbol == Prediction.symbol,
                latest_subq.c.max_gen == Prediction.generated_at,
            ),
        )
        .where(Prediction.horizon == horizon, Prediction.signal > 0.1)
        .order_by(Prediction.signal.desc())
        .limit(limit)
    )
    result = await db.execute(q)
    data = [_row_to_signal(p, s) for p, s in result.all()]
    return {"data": data, "meta": {"horizon": horizon, "limit": limit}, "errors": []}


@router.get("/top-sells", response_model=dict)
async def get_top_sells(
    horizon: str = "10d",
    limit: int = 10,
    db: AsyncSession = Depends(get_db),
):
    latest_subq = (
        select(Prediction.symbol, func.max(Prediction.generated_at).label("max_gen"))
        .where(Prediction.horizon == horizon)
        .group_by(Prediction.symbol)
        .subquery()
    )
    q = (
        select(Prediction, Stock)
        .outerjoin(Stock, Stock.symbol == Prediction.symbol)
        .join(
            latest_subq,
            and_(
                latest_subq.c.symbol == Prediction.symbol,
                latest_subq.c.max_gen == Prediction.generated_at,
            ),
        )
        .where(Prediction.horizon == horizon, Prediction.signal < -0.1)
        .order_by(Prediction.signal.asc())
        .limit(limit)
    )
    result = await db.execute(q)
    data = [_row_to_signal(p, s) for p, s in result.all()]
    return {"data": data, "meta": {"horizon": horizon, "limit": limit}, "errors": []}
