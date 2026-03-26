from sqlalchemy import BigInteger, Column, Index, Numeric, String, TIMESTAMP, Integer
from app.database import Base

class OrderBookSnapshot(Base):
    __tablename__ = "order_book_snapshots"
    id = Column(BigInteger, primary_key=True)
    symbol = Column(String(20), index=True)
    timestamp = Column(TIMESTAMP(timezone=True), index=True)
    
    bid_price_1 = Column(Numeric(10, 2))
    bid_qty_1 = Column(Integer)
    ask_price_1 = Column(Numeric(10, 2))
    ask_qty_1 = Column(Integer)
    
    bid_price_2 = Column(Numeric(10, 2))
    bid_qty_2 = Column(Integer)
    ask_price_2 = Column(Numeric(10, 2))
    ask_qty_2 = Column(Integer)

    bid_price_3 = Column(Numeric(10, 2))
    bid_qty_3 = Column(Integer)
    ask_price_3 = Column(Numeric(10, 2))
    ask_qty_3 = Column(Integer)

    bid_price_4 = Column(Numeric(10, 2))
    bid_qty_4 = Column(Integer)
    ask_price_4 = Column(Numeric(10, 2))
    ask_qty_4 = Column(Integer)

    bid_price_5 = Column(Numeric(10, 2))
    bid_qty_5 = Column(Integer)
    ask_price_5 = Column(Numeric(10, 2))
    ask_qty_5 = Column(Integer)

    order_imbalance = Column(Numeric(6, 4))
    micro_price = Column(Numeric(10, 2))
    spread = Column(Numeric(10, 2))

class SpoofingEvent(Base):
    __tablename__ = "spoofing_events"
    id = Column(BigInteger, primary_key=True)
    symbol = Column(String(20))
    timestamp = Column(TIMESTAMP(timezone=True))
    side = Column(String(10)) # 'BID' or 'ASK'
    cancelled_qty = Column(Integer)
    impact_bps = Column(Numeric(6, 2))

class FootprintCache(Base):
    """Stores 1-minute footprint aggregations (VPOC, Delta)"""
    __tablename__ = "footprint_cache"
    id = Column(BigInteger, primary_key=True)
    symbol = Column(String(20))
    bar_time = Column(TIMESTAMP(timezone=True))
    vpoc_price = Column(Numeric(10, 2))
    delta = Column(Integer)
    cumulative_delta = Column(Integer)

class OrderFlowSignal(Base):
    __tablename__ = "order_flow_signals"
    id = Column(BigInteger, primary_key=True)
    symbol = Column(String(20))
    timestamp = Column(TIMESTAMP(timezone=True))
    signal_type = Column(String(50)) # e.g., 'ABSORPTION', 'EXHAUSTION'
    confidence = Column(Numeric(4, 2))
