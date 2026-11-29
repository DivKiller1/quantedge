from sqlalchemy import BigInteger, Column, Numeric, String, TIMESTAMP
from app.database import Base

class SignalAuditLog(Base):
    __tablename__ = "signal_audit_logs"
    id = Column(BigInteger, primary_key=True)
    symbol = Column(String(20))
    timestamp = Column(TIMESTAMP(timezone=True))
    model_version = Column(String(50))
    raw_score = Column(Numeric(10, 6))
    rank_normalized_score = Column(Numeric(10, 6))
    feature_vector_hash = Column(String(64)) # Ensures reproducibility
    ic_252d = Column(Numeric(6, 4)) # Information Coefficient at time of signal
    
class TradeAuditLog(Base):
    __tablename__ = "trade_audit_logs"
    id = Column(BigInteger, primary_key=True)
    symbol = Column(String(20))
    timestamp = Column(TIMESTAMP(timezone=True))
    action = Column(String(10)) # BUY, SELL
    target_weight = Column(Numeric(6, 4))
    kelly_fraction = Column(Numeric(6, 4))
    estimated_cost_bps = Column(Numeric(6, 2))
    circuit_breaker_state = Column(String(20)) # NORMAL, WARNING, HALT

class ModelVersionLog(Base):
    __tablename__ = "model_version_logs"
    id = Column(BigInteger, primary_key=True)
    model_name = Column(String(50)) # e.g. "lightgbm_10d"
    version = Column(String(50))
    deployed_at = Column(TIMESTAMP(timezone=True))
    training_memory_used_mb = Column(Numeric(8, 2)) # Logging memory constraints
    ic_validation_score = Column(Numeric(6, 4))
    fdr_threshold = Column(Numeric(6, 4))
