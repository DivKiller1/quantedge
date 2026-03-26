from sqlalchemy import BigInteger, Column, Index, Numeric, String, TIMESTAMP
from sqlalchemy.dialects.postgresql import JSONB

from app.database import Base


class MarketSnapshot(Base):
    __tablename__ = "market_snapshots"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    snapshot_time = Column(TIMESTAMP(timezone=True), nullable=False)

    vix = Column(Numeric(10, 4))
    nifty_breadth = Column(Numeric(10, 4))
    fii_dii_json = Column(JSONB)
    extra = Column(JSONB)

    __table_args__ = (Index("idx_market_snapshot_time", "snapshot_time"),)

