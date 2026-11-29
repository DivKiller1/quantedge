from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel


class SignalOut(BaseModel):
    id: int
    symbol: str
    company_name: Optional[str] = None
    sector: Optional[str] = None
    generated_at: datetime
    horizon: str
    model_used: str
    current_price: Optional[float] = None
    signal: Optional[float] = None
    confidence: Optional[float] = None
    target_price: Optional[float] = None
    stop_loss: Optional[float] = None
    upper_band: Optional[float] = None
    lower_band: Optional[float] = None
    regime: Optional[str] = None
    shap_json: Optional[Any] = None

    model_config = {"from_attributes": True}
