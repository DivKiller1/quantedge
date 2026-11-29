import uuid

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models.portfolio import Portfolio, Position
from app.schemas.portfolio import PortfolioOut

router = APIRouter()


async def _get_or_create_default(db: AsyncSession) -> Portfolio:
    result = await db.execute(
        select(Portfolio)
        .options(selectinload(Portfolio.positions))
        .order_by(Portfolio.created_at)
        .limit(1)
    )
    portfolio = result.scalar_one_or_none()
    if portfolio is None:
        portfolio = Portfolio(name="Default", base_currency="INR")
        db.add(portfolio)
        await db.commit()
        await db.refresh(portfolio)
        # Re-load with positions
        result2 = await db.execute(
            select(Portfolio)
            .options(selectinload(Portfolio.positions))
            .where(Portfolio.id == portfolio.id)
        )
        portfolio = result2.scalar_one()
    return portfolio


@router.get("/", response_model=dict)
async def get_portfolio(db: AsyncSession = Depends(get_db)):
    portfolio = await _get_or_create_default(db)
    return {
        "data": PortfolioOut.model_validate(portfolio).model_dump(mode="json"),
        "meta": {},
        "errors": [],
    }


@router.post("/", response_model=dict, status_code=201)
async def create_portfolio(name: str = "Default", db: AsyncSession = Depends(get_db)):
    portfolio = Portfolio(name=name, base_currency="INR")
    db.add(portfolio)
    await db.commit()
    await db.refresh(portfolio)
    return {
        "data": PortfolioOut.model_validate(portfolio).model_dump(mode="json"),
        "meta": {},
        "errors": [],
    }
