from datetime import datetime
from typing import Any, List, Optional
from pydantic import BaseModel, Field, model_validator


class BacktestRunRequest(BaseModel):
    strategy: str
    start_date: str
    end_date: str
    symbols: List[str] = Field(min_length=1, max_length=1)
    params: Optional[Any] = None

    @model_validator(mode="after")
    def validate_v1_contract(self):
        if self.strategy not in {"buy_hold", "sma_cross"}:
            raise ValueError("Milestone 1 supports strategy 'buy_hold' or 'sma_cross'")
        if self.start_date >= self.end_date:
            raise ValueError("start_date must be before end_date")
        return self


class BacktestRunOut(BaseModel):
    id: int
    created_at: datetime
    status: str
    config: Any
    result: Optional[Any] = None
    error: Optional[Any] = None

    model_config = {"from_attributes": True}
