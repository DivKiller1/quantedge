from datetime import datetime
from typing import List, Optional
from uuid import UUID
from pydantic import BaseModel


class PositionOut(BaseModel):
    id: int
    symbol: str
    quantity: int
    avg_price: Optional[float] = None
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class PortfolioOut(BaseModel):
    id: UUID
    name: str
    base_currency: str
    created_at: datetime
    positions: List[PositionOut] = []

    model_config = {"from_attributes": True}
