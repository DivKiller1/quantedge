"""Run once to seed the 50+ stock universe."""

from __future__ import annotations

import asyncio
from datetime import date

from sqlalchemy import select

from app.database import AsyncSessionLocal
from app.models.stock import Stock


UNIVERSE = [
    {"symbol": "RELIANCE.NS", "company_name": "Reliance Industries", "sector": "Energy", "nifty_weight": 10.2, "is_fo": True},
    {"symbol": "TCS.NS", "company_name": "Tata Consultancy Services", "sector": "IT", "nifty_weight": 4.1, "is_fo": True},
    {"symbol": "HDFCBANK.NS", "company_name": "HDFC Bank", "sector": "Banking", "nifty_weight": 7.8, "is_fo": True},
    {"symbol": "INFY.NS", "company_name": "Infosys", "sector": "IT", "nifty_weight": 3.2, "is_fo": True},
    {"symbol": "ICICIBANK.NS", "company_name": "ICICI Bank", "sector": "Banking", "nifty_weight": 5.1, "is_fo": True},
    {"symbol": "HINDUNILVR.NS", "company_name": "Hindustan Unilever", "sector": "FMCG", "nifty_weight": 1.8, "is_fo": True},
    {"symbol": "SBIN.NS", "company_name": "State Bank of India", "sector": "Banking", "nifty_weight": 2.4, "is_fo": True},
    {"symbol": "BHARTIARTL.NS", "company_name": "Bharti Airtel", "sector": "Telecom", "nifty_weight": 2.9, "is_fo": True},
    {"symbol": "WIPRO.NS", "company_name": "Wipro", "sector": "IT", "nifty_weight": 0.8, "is_fo": True},
    {"symbol": "TATAMOTORS.NS", "company_name": "Tata Motors", "sector": "Auto", "nifty_weight": 1.1, "is_fo": True},
    {"symbol": "AXISBANK.NS", "company_name": "Axis Bank", "sector": "Banking", "nifty_weight": 2.1, "is_fo": True},
    {"symbol": "KOTAKBANK.NS", "company_name": "Kotak Mahindra Bank", "sector": "Banking", "nifty_weight": 2.0, "is_fo": True},
    {"symbol": "LT.NS", "company_name": "Larsen & Toubro", "sector": "Infra", "nifty_weight": 2.8, "is_fo": True},
    {"symbol": "MARUTI.NS", "company_name": "Maruti Suzuki", "sector": "Auto", "nifty_weight": 1.2, "is_fo": True},
    {"symbol": "SUNPHARMA.NS", "company_name": "Sun Pharmaceutical", "sector": "Pharma", "nifty_weight": 1.4, "is_fo": True},
    {"symbol": "ADANIENT.NS", "company_name": "Adani Enterprises", "sector": "Conglomerate", "nifty_weight": 1.1, "is_fo": True},
    {"symbol": "BAJFINANCE.NS", "company_name": "Bajaj Finance", "sector": "NBFC", "nifty_weight": 1.6, "is_fo": True},
    {"symbol": "ITC.NS", "company_name": "ITC Ltd", "sector": "FMCG", "nifty_weight": 2.1, "is_fo": True},
    {"symbol": "TITAN.NS", "company_name": "Titan Company", "sector": "Consumer", "nifty_weight": 0.9, "is_fo": True},
    {"symbol": "NESTLEIND.NS", "company_name": "Nestle India", "sector": "FMCG", "nifty_weight": 0.7, "is_fo": True},
    {"symbol": "HCLTECH.NS", "company_name": "HCL Technologies", "sector": "IT", "nifty_weight": 1.5, "is_fo": True},
    {"symbol": "ONGC.NS", "company_name": "ONGC", "sector": "Energy", "nifty_weight": 1.0, "is_fo": True},
    {"symbol": "NTPC.NS", "company_name": "NTPC Ltd", "sector": "Power", "nifty_weight": 1.0, "is_fo": True},
    {"symbol": "POWERGRID.NS", "company_name": "Power Grid Corp", "sector": "Power", "nifty_weight": 0.8, "is_fo": True},
    {"symbol": "TECHM.NS", "company_name": "Tech Mahindra", "sector": "IT", "nifty_weight": 0.6, "is_fo": True},
    {"symbol": "TATASTEEL.NS", "company_name": "Tata Steel", "sector": "Metals", "nifty_weight": 0.7, "is_fo": True},
    {"symbol": "HINDALCO.NS", "company_name": "Hindalco Industries", "sector": "Metals", "nifty_weight": 0.6, "is_fo": True},
    {"symbol": "JSWSTEEL.NS", "company_name": "JSW Steel", "sector": "Metals", "nifty_weight": 0.6, "is_fo": True},
    {"symbol": "DRREDDY.NS", "company_name": "Dr Reddy's Laboratories", "sector": "Pharma", "nifty_weight": 0.6, "is_fo": True},
    {"symbol": "CIPLA.NS", "company_name": "Cipla", "sector": "Pharma", "nifty_weight": 0.5, "is_fo": True},
    {"symbol": "DIVISLAB.NS", "company_name": "Divi's Laboratories", "sector": "Pharma", "nifty_weight": 0.5, "is_fo": True},
    {"symbol": "APOLLOHOSP.NS", "company_name": "Apollo Hospitals", "sector": "Healthcare", "nifty_weight": 0.6, "is_fo": True},
    {"symbol": "EICHERMOT.NS", "company_name": "Eicher Motors", "sector": "Auto", "nifty_weight": 0.5, "is_fo": True},
    {"symbol": "BAJAJ-AUTO.NS", "company_name": "Bajaj Auto", "sector": "Auto", "nifty_weight": 0.8, "is_fo": True},
    {"symbol": "HEROMOTOCO.NS", "company_name": "Hero MotoCorp", "sector": "Auto", "nifty_weight": 0.4, "is_fo": True},
    {"symbol": "INDUSINDBK.NS", "company_name": "IndusInd Bank", "sector": "Banking", "nifty_weight": 0.7, "is_fo": True},
    {"symbol": "GRASIM.NS", "company_name": "Grasim Industries", "sector": "Conglomerate", "nifty_weight": 0.7, "is_fo": True},
    {"symbol": "COALINDIA.NS", "company_name": "Coal India", "sector": "Energy", "nifty_weight": 0.7, "is_fo": True},
    {"symbol": "TATACONSUM.NS", "company_name": "Tata Consumer Products", "sector": "FMCG", "nifty_weight": 0.5, "is_fo": True},
    {"symbol": "BPCL.NS", "company_name": "BPCL", "sector": "Energy", "nifty_weight": 0.4, "is_fo": True},
    {"symbol": "BRITANNIA.NS", "company_name": "Britannia Industries", "sector": "FMCG", "nifty_weight": 0.4, "is_fo": True},
    {"symbol": "ASIANPAINT.NS", "company_name": "Asian Paints", "sector": "Consumer", "nifty_weight": 0.8, "is_fo": True},
    {"symbol": "ULTRACEMCO.NS", "company_name": "UltraTech Cement", "sector": "Cement", "nifty_weight": 0.8, "is_fo": True},
    {"symbol": "SBILIFE.NS", "company_name": "SBI Life Insurance", "sector": "Insurance", "nifty_weight": 0.6, "is_fo": True},
    {"symbol": "HDFCLIFE.NS", "company_name": "HDFC Life Insurance", "sector": "Insurance", "nifty_weight": 0.5, "is_fo": True},
    {"symbol": "SHRIRAMFIN.NS", "company_name": "Shriram Finance", "sector": "NBFC", "nifty_weight": 0.4, "is_fo": True},
    {"symbol": "BAJAJFINSV.NS", "company_name": "Bajaj Finserv", "sector": "NBFC", "nifty_weight": 0.5, "is_fo": True},
    {"symbol": "TRENT.NS", "company_name": "Trent Ltd", "sector": "Retail", "nifty_weight": 0.4, "is_fo": True},
    {"symbol": "LTIM.NS", "company_name": "LTIMindtree", "sector": "IT", "nifty_weight": 0.3, "is_fo": True},
    {"symbol": "UPL.NS", "company_name": "UPL Ltd", "sector": "Chemicals", "nifty_weight": 0.2, "is_fo": True},
    {"symbol": "PIDILITIND.NS", "company_name": "Pidilite Industries", "sector": "Chemicals", "nifty_weight": 0.0, "is_fo": False},
    {"symbol": "HAVELLS.NS", "company_name": "Havells India", "sector": "Consumer", "nifty_weight": 0.0, "is_fo": False},
    {"symbol": "DMART.NS", "company_name": "Avenue Supermarts", "sector": "Retail", "nifty_weight": 0.0, "is_fo": False},
]


async def seed() -> None:
    async with AsyncSessionLocal() as session:
        for item in UNIVERSE:
            existing = await session.scalar(select(Stock).where(Stock.symbol == item["symbol"]))
            if existing:
                continue
            session.add(
                Stock(
                    symbol=item["symbol"],
                    company_name=item.get("company_name"),
                    sector=item.get("sector"),
                    nifty_weight=item.get("nifty_weight"),
                    is_fo=item.get("is_fo", False),
                    is_active=True,
                    added_date=date.today(),
                )
            )
        await session.commit()


def main() -> None:
    asyncio.run(seed())


if __name__ == "__main__":
    main()

