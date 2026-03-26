from datetime import date
from typing import Optional
from pydantic import BaseModel


class StockOut(BaseModel):
    symbol: str
    company_name: Optional[str] = None
    sector: Optional[str] = None
    nifty_weight: Optional[float] = None
    is_fo: bool = False
    is_active: bool = True
    added_date: Optional[date] = None

    model_config = {"from_attributes": True}
