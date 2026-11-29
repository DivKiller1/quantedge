from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel


class MarketSnapshotOut(BaseModel):
    snapshot_time: datetime
    vix: Optional[float] = None
    nifty_breadth: Optional[float] = None
    fii_dii_json: Optional[Any] = None
    nifty50: Optional[float] = None
    nifty50_change_pct: Optional[float] = None
    nifty_bank: Optional[float] = None
    nifty_bank_change_pct: Optional[float] = None
    extra: Optional[Any] = None

    model_config = {"from_attributes": True}
