from sqlalchemy import Boolean, Column, Date, Numeric, String

from app.database import Base


class Stock(Base):
    __tablename__ = "stocks"

    symbol = Column(String(20), primary_key=True)
    company_name = Column(String(200))
    sector = Column(String(60))
    nifty_weight = Column(Numeric(6, 4))
    is_fo = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    added_date = Column(Date)

