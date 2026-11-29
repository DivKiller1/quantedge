import uuid

from sqlalchemy import BigInteger, Column, ForeignKey, Numeric, String, TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class Portfolio(Base):
    __tablename__ = "portfolios"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(BigInteger, ForeignKey("users.id"), nullable=True, index=True)
    name = Column(String(80), nullable=False, default="Default")
    base_currency = Column(String(10), nullable=False, default="INR")
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)

    trades = relationship("Trade", back_populates="portfolio", cascade="all, delete-orphan")
    positions = relationship("Position", back_populates="portfolio", cascade="all, delete-orphan")


class Position(Base):
    __tablename__ = "positions"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    portfolio_id = Column(UUID(as_uuid=True), ForeignKey("portfolios.id"), index=True, nullable=False)
    symbol = Column(String(20), nullable=False, index=True)
    quantity = Column(BigInteger, nullable=False, default=0)
    avg_price = Column(Numeric(12, 4))
    updated_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())

    portfolio = relationship("Portfolio", back_populates="positions")

