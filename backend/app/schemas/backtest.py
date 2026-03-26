from datetime import datetime
from typing import Any, List, Optional
from pydantic import BaseModel


class BacktestRunRequest(BaseModel):
    strategy: str
    start_date: str
    end_date: str
    symbols: Optional[List[str]] = None
    params: Optional[Any] = None


class BacktestRunOut(BaseModel):
    id: int
    created_at: datetime
    status: str
    config: Any
    result: Optional[Any] = None
    error: Optional[Any] = None

    model_config = {"from_attributes": True}
