from sqlalchemy import BigInteger, Column, Index, String, TIMESTAMP
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func

from app.database import Base


class BacktestRun(Base):
    __tablename__ = "backtest_runs"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    status = Column(String(20), nullable=False, default="queued")
    config = Column(JSONB, nullable=False)
    result = Column(JSONB)
    error = Column(JSONB)

    __table_args__ = (Index("idx_backtest_created_at", "created_at"),)

