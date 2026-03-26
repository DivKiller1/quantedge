from sqlalchemy import BigInteger, Column, Date, Integer, Numeric, String, TIMESTAMP
from app.database import Base

class EpsSurprise(Base):
    __tablename__ = "eps_surprises"
    id = Column(BigInteger, primary_key=True)
    symbol = Column(String(20))
    announce_date = Column(Date)
    estimated_eps = Column(Numeric(10, 4))
    actual_eps = Column(Numeric(10, 4))
    surprise_pct = Column(Numeric(10, 4))

class InsiderTransaction(Base):
    __tablename__ = "insider_transactions"
    id = Column(BigInteger, primary_key=True)
    symbol = Column(String(20))
    transaction_date = Column(Date)
    insider_name = Column(String(100))
    transaction_type = Column(String(20)) # 'BUY', 'SELL'
    shares = Column(BigInteger)
    value = Column(Numeric(15, 2))

class AnalystRecommendation(Base):
    __tablename__ = "analyst_recommendations"
    id = Column(BigInteger, primary_key=True)
    symbol = Column(String(20))
    date = Column(Date)
    strong_buy = Column(Integer)
    buy = Column(Integer)
    hold = Column(Integer)
    sell = Column(Integer)
    strong_sell = Column(Integer)
    consensus_score = Column(Numeric(4, 2)) # 1 (Strong Buy) to 5 (Strong Sell)

class WeatherSignal(Base):
    __tablename__ = "weather_signals"
    id = Column(BigInteger, primary_key=True)
    date = Column(Date, unique=True)
    monsoon_deficit_pct = Column(Numeric(6, 2))
    temp_anomaly_c = Column(Numeric(6, 2))

class CryptoMacroSignal(Base):
    __tablename__ = "crypto_macro_signals"
    id = Column(BigInteger, primary_key=True)
    date = Column(Date, unique=True)
    btc_dominance_pct = Column(Numeric(6, 2))
    fear_greed_index = Column(Integer)
    market_cap_change_24h = Column(Numeric(8, 4))
