from sqlalchemy import BigInteger, Column, Index, Numeric, String, TIMESTAMP
from sqlalchemy.dialects.postgresql import JSONB

from app.database import Base


class PatternSignal(Base):
    __tablename__ = "pattern_signals"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    symbol = Column(String(20), nullable=False)
    detected_at = Column(TIMESTAMP(timezone=True), nullable=False)
    pattern_type = Column(String(60), nullable=False)
    confidence = Column(Numeric(5, 4))
    payload = Column(JSONB)

    __table_args__ = (
        Index("idx_pattern_symbol_time", "symbol", "detected_at"),
    )

