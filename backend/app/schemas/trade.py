from datetime import datetime
from typing import Any, Optional
from uuid import UUID
from pydantic import BaseModel


class TradeCreate(BaseModel):
    symbol: str
    direction: str  # LONG or SHORT
    entry_price: float
    quantity: int
    stop_loss_entry: Optional[float] = None
    target_entry: Optional[float] = None
    horizon: Optional[str] = "10d"
    notes: Optional[str] = None
    portfolio_id: Optional[UUID] = None


class TradeOut(BaseModel):
    id: int
    symbol: str
    direction: str
    entry_date: datetime
    entry_price: float
    quantity: int
    exit_date: Optional[datetime] = None
    exit_price: Optional[float] = None
    stop_loss_entry: Optional[float] = None
    target_entry: Optional[float] = None
    horizon: Optional[str] = None
    notes: Optional[str] = None
    status: str
    pnl_pct: Optional[float] = None
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class PostmortemOut(BaseModel):
    id: int
    trade_id: int
    mistake_types: Optional[Any] = None
    lesson_cards: Optional[Any] = None
    regime_at_entry: Optional[str] = None
    regime_at_exit: Optional[str] = None
    entry_quality_score: Optional[float] = None
    generated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}
