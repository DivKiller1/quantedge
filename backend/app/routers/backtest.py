from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.backtest import BacktestRun
from app.schemas.backtest import BacktestRunRequest, BacktestRunOut

router = APIRouter()


@router.post("/run", response_model=dict, status_code=202)
async def run_backtest(body: BacktestRunRequest, db: AsyncSession = Depends(get_db)):
    config = body.model_dump()
    run = BacktestRun(status="queued", config=config)
    db.add(run)
    await db.commit()
    await db.refresh(run)
    return {
        "data": BacktestRunOut.model_validate(run).model_dump(mode="json"),
        "meta": {"message": "Backtest queued. Runs are processed by the scheduler."},
        "errors": [],
    }


@router.get("/runs", response_model=dict)
async def list_runs(page: int = 1, per_page: int = 50, db: AsyncSession = Depends(get_db)):
    total_res = await db.execute(select(func.count()).select_from(BacktestRun))
    total = total_res.scalar_one()

    q = (
        select(BacktestRun)
        .order_by(BacktestRun.created_at.desc())
        .offset((page - 1) * per_page)
        .limit(per_page)
    )
    result = await db.execute(q)
    runs = result.scalars().all()
    return {
        "data": [BacktestRunOut.model_validate(r).model_dump(mode="json") for r in runs],
        "meta": {"page": page, "per_page": per_page, "total": total},
        "errors": [],
    }


@router.get("/runs/{run_id}", response_model=dict)
async def get_run(run_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(BacktestRun).where(BacktestRun.id == run_id))
    run = result.scalar_one_or_none()
    if not run:
        raise HTTPException(status_code=404, detail=f"Run {run_id} not found")
    return {
        "data": BacktestRunOut.model_validate(run).model_dump(mode="json"),
        "meta": {},
        "errors": [],
    }
