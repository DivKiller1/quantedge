from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Mapping, Optional


class AssetClass(StrEnum):
    EQUITY = "equity"
    ETF = "etf"
    FX = "fx"
    CRYPTO = "crypto"
    COMMODITY = "commodity"
    RATES = "rates"
    FIXED_INCOME = "fixed_income"
    VOLATILITY = "volatility"
    PREDICTION = "prediction"


class InstrumentType(StrEnum):
    STOCK = "stock"
    ETF = "etf"
    SPOT_FX = "spot_fx"
    CRYPTO_SPOT = "crypto_spot"
    PERPETUAL = "perpetual"
    FUTURE = "future"
    OPTION = "option"
    BOND = "bond"
    INDEX = "index"
    PREDICTION_CONTRACT = "prediction_contract"


@dataclass(frozen=True, slots=True)
class Venue:
    code: str
    timezone: str = "UTC"
    country: Optional[str] = None


@dataclass(frozen=True, slots=True)
class Instrument:
    """Vendor-neutral identity and trading semantics for any supported instrument."""

    instrument_id: str
    symbol: str
    asset_class: AssetClass
    instrument_type: InstrumentType
    venue: Venue
    quote_currency: str
    base_currency: Optional[str] = None
    settlement_currency: Optional[str] = None
    tick_size: str = "0.01"
    lot_size: str = "1"
    multiplier: str = "1"
    underlying_id: Optional[str] = None
    expiry: Optional[str] = None
    strike: Optional[str] = None
    option_type: Optional[str] = None
    metadata: Mapping[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.instrument_id.strip():
            raise ValueError("instrument_id cannot be empty")
        if not self.symbol.strip():
            raise ValueError("symbol cannot be empty")
        if self.instrument_type == InstrumentType.OPTION and not self.underlying_id:
            raise ValueError("options require underlying_id")
