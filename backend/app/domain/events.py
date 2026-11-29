from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import StrEnum
from typing import Any, Mapping, Optional


class EventType(StrEnum):
    TRADE = "trade"
    QUOTE = "quote"
    BAR = "bar"
    ORDER_BOOK = "order_book"
    CORPORATE_ACTION = "corporate_action"
    FUNDING = "funding"
    OPEN_INTEREST = "open_interest"
    NEWS = "news"
    MACRO = "macro"
    SIGNAL = "signal"
    TARGET = "target"
    RISK_DECISION = "risk_decision"
    ORDER = "order"
    FILL = "fill"
    POSITION = "position"
    BALANCE = "balance"
    HEALTH = "health"


@dataclass(frozen=True, slots=True)
class MarketEvent:
    event_type: EventType
    event_time: datetime
    source: str
    instrument_id: Optional[str] = None
    receive_time: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    sequence: Optional[int] = None
    payload: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.event_time.tzinfo is None:
            raise ValueError("event_time must be timezone-aware")
        if self.receive_time.tzinfo is None:
            raise ValueError("receive_time must be timezone-aware")
