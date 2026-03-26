import uuid

from sqlalchemy import BigInteger, Column, ForeignKey, Numeric, String, Text, TIMESTAMP
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import relationship

from app.database import Base


class Trade(Base):
    __tablename__ = "trades"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    portfolio_id = Column(UUID(as_uuid=True), ForeignKey("portfolios.id"))
    symbol = Column(String(20), nullable=False)
    direction = Column(String(5), nullable=False)  # LONG/SHORT
    entry_date = Column(TIMESTAMP(timezone=True), nullable=False)
    entry_price = Column(Numeric(12, 4), nullable=False)
    quantity = Column(BigInteger, nullable=False)
    exit_date = Column(TIMESTAMP(timezone=True))
    exit_price = Column(Numeric(12, 4))
    stop_loss_entry = Column(Numeric(12, 4))
    target_entry = Column(Numeric(12, 4))
    horizon = Column(String(10))
    notes = Column(Text)
    status = Column(String(10), default="open")
    pnl_pct = Column(Numeric(8, 4))

    model_signal_at_entry = Column(Numeric(5, 4))
    model_regime_at_entry = Column(String(30))
    model_target_at_entry = Column(Numeric(12, 4))
    model_stop_at_entry = Column(Numeric(12, 4))
    model_confidence_at_entry = Column(Numeric(5, 4))
    model_shap_at_entry = Column(JSONB)
    created_at = Column(TIMESTAMP(timezone=True))

    portfolio = relationship("Portfolio", back_populates="trades")
    postmortem = relationship("TradePostmortem", back_populates="trade", uselist=False)


class TradePostmortem(Base):
    __tablename__ = "trade_postmortems"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    trade_id = Column(BigInteger, ForeignKey("trades.id"))
    mistake_types = Column(JSONB)  # list of strings
    lesson_cards = Column(JSONB)  # list of {type, message, data}
    news_events = Column(JSONB)
    shap_at_entry = Column(JSONB)
    regime_at_entry = Column(String(30))
    regime_at_exit = Column(String(30))
    entry_quality_score = Column(Numeric(5, 4))
    generated_at = Column(TIMESTAMP(timezone=True))

    trade = relationship("Trade", back_populates="postmortem")

