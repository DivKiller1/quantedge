from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.trade import TradePostmortem

router = APIRouter()

_CURRICULUM = [
    {
        "id": "signals",
        "title": "Reading AI Signals",
        "description": "How to interpret model confidence, signal scores (-1 to +1), and regime context.",
        "topics": ["Signal score meaning", "Confidence thresholds", "Regime-aware interpretation"],
        "status": "available",
    },
    {
        "id": "setups",
        "title": "Technical Chart Setups",
        "description": "Chart patterns automatically scanned by the engine and how to validate them.",
        "topics": ["Breakout patterns", "Support/resistance", "Volume confirmation"],
        "status": "available",
    },
    {
        "id": "ml_models",
        "title": "ML Models Explained",
        "description": "LightGBM, Temporal Fusion Transformer, N-HiTS, and HMM regime detection.",
        "topics": ["LightGBM features", "TFT attention", "Regime states", "SHAP explanations"],
        "status": "available",
    },
    {
        "id": "risk",
        "title": "Risk Management",
        "description": "Position sizing, stop-loss placement, and portfolio heat.",
        "topics": ["Kelly criterion", "ATR-based stops", "Portfolio correlation"],
        "status": "available",
    },
    {
        "id": "postmortems",
        "title": "Trade Post-Mortems",
        "description": "AI-generated lesson cards from your closed trades.",
        "topics": ["Mistake classification", "Entry quality scoring", "News impact"],
        "status": "dynamic",
    },
]


@router.get("/", response_model=dict)
async def learn_home(db: AsyncSession = Depends(get_db)):
    # Count postmortems generated so far
    pm_res = await db.execute(select(func.count()).select_from(TradePostmortem))
    pm_count = pm_res.scalar_one()

    # Enrich postmortems topic with real count
    curriculum = [c.copy() for c in _CURRICULUM]
    for c in curriculum:
        if c["id"] == "postmortems":
            c["postmortem_count"] = pm_count

    return {
        "data": {
            "status": "available",
            "curriculum": curriculum,
            "postmortem_count": pm_count,
        },
        "meta": {},
        "errors": [],
    }
