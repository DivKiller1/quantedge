from sqlalchemy import BigInteger, Column, Index, Numeric, String, TIMESTAMP, UniqueConstraint

from app.database import Base


class PriceBar(Base):
    __tablename__ = "price_bars"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    symbol = Column(String(20), nullable=False)
    bar_time = Column(TIMESTAMP(timezone=True), nullable=False)
    open = Column(Numeric(12, 4))
    high = Column(Numeric(12, 4))
    low = Column(Numeric(12, 4))
    close = Column(Numeric(12, 4))
    adj_close = Column(Numeric(12, 4))
    volume = Column(BigInteger)
    log_return = Column(Numeric(10, 6))
    adj_log_return = Column(Numeric(10, 6))
    realized_vol = Column(Numeric(10, 6))
    atr_14 = Column(Numeric(10, 4))

    __table_args__ = (
        UniqueConstraint("symbol", "bar_time", name="uq_price_symbol_time"),
        Index("idx_price_symbol_time", "symbol", "bar_time"),
    )

