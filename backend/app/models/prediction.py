from sqlalchemy import BigInteger, Column, Index, JSON, Numeric, String, TIMESTAMP, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB

from app.database import Base


class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    symbol = Column(String(20), nullable=False)
    generated_at = Column(TIMESTAMP(timezone=True), nullable=False)
    horizon = Column(String(10), nullable=False)  # 10d/1m/3m/1y
    model_used = Column(String(30), nullable=False)
    current_price = Column(Numeric(12, 4))
    signal = Column(Numeric(5, 4))  # -1 to +1 (spec)
    confidence = Column(Numeric(5, 4))  # 0 to 1
    target_price = Column(Numeric(12, 4))
    stop_loss = Column(Numeric(12, 4))
    upper_band = Column(Numeric(12, 4))  # P90
    lower_band = Column(Numeric(12, 4))  # P10
    regime = Column(String(30))
    shap_json = Column(JSONB)

    __table_args__ = (
        UniqueConstraint("symbol", "generated_at", "horizon", name="uq_pred"),
        Index("idx_pred_symbol_horizon", "symbol", "horizon", "generated_at"),
    )

