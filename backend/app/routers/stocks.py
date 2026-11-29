from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.stock import Stock
from app.schemas.stock import StockOut

router = APIRouter()


@router.get("/", response_model=dict)
async def list_stocks(
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=1, le=200),
    sector: Optional[str] = None,
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    q = select(Stock).where(Stock.is_active == True)
    if sector:
        q = q.where(Stock.sector.ilike(f"%{sector}%"))
    if search:
        q = q.where(
            Stock.symbol.ilike(f"%{search}%") | Stock.company_name.ilike(f"%{search}%")
        )
    count_q = select(func.count()).select_from(q.subquery())
    total_res = await db.execute(count_q)
    total = total_res.scalar_one()

    q = q.order_by(Stock.symbol).offset((page - 1) * per_page).limit(per_page)
    result = await db.execute(q)
    stocks = result.scalars().all()

    return {
        "data": [StockOut.model_validate(s).model_dump() for s in stocks],
        "meta": {"page": page, "per_page": per_page, "total": total},
        "errors": [],
    }


@router.get("/{symbol}", response_model=dict)
async def get_stock(symbol: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Stock).where(Stock.symbol == symbol.upper()))
    stock = result.scalar_one_or_none()
    if not stock:
        return {"data": None, "meta": {}, "errors": [{"message": f"Stock {symbol} not found"}]}
    return {"data": StockOut.model_validate(stock).model_dump(), "meta": {}, "errors": []}
