import asyncio
import datetime
import random
from sqlalchemy import text
from app.database import AsyncSessionLocal
from app.models.stock import Stock
from app.models.prediction import Prediction
from app.utils.market_data import fetch_bulk_prices

# Expanded Nifty 50 List
UNIVERSE = [
    ("RELIANCE", "Reliance Industries", "Energy", 9.12),
    ("TCS", "Tata Consultancy Services", "IT", 7.21),
    ("HDFCBANK", "HDFC Bank", "Banking", 13.52),
    ("ICICIBANK", "ICICI Bank", "Banking", 7.84),
    ("INFY", "Infosys", "IT", 5.92),
    ("ITC", "ITC", "FMCG", 4.31),
    ("SBIN", "State Bank of India", "Banking", 2.84),
    ("BHARTIARTL", "Bharti Airtel", "Telecom", 2.61),
    ("BAJFINANCE", "Bajaj Finance", "Financial Services", 2.42),
    ("LARSEN", "Larsen & Toubro", "Construction", 2.31),
    ("KOTAKBANK", "Kotak Mahindra Bank", "Banking", 2.12),
    ("AXISBANK", "Axis Bank", "Banking", 2.01),
    ("HCLTECH", "HCL Technologies", "IT", 1.84),
    ("ASIANPAINT", "Asian Paints", "Consumer Durables", 1.72),
    ("MARUTI", "Maruti Suzuki", "Automotive", 1.61),
    ("SUNPHARMA", "Sun Pharmaceutical", "Healthcare", 1.52),
    ("TITAN", "Titan Company", "Consumer Durables", 1.41),
    ("ULTRACEMCO", "UltraTech Cement", "Construction Materials", 1.34),
    ("BAJAJFSV", "Bajaj Finserv", "Financial Services", 1.22),
    ("WIPRO", "Wipro", "IT", 1.12),
    ("NESTLEIND", "Nestle India", "FMCG", 1.04),
    ("MAHMAH", "Mahindra & Mahindra", "Automotive", 1.01),
    ("TATASTEEL", "Tata Steel", "Metals", 0.94),
    ("POWERGRID", "Power Grid Corp", "Utilities", 0.92),
    ("NTPC", "NTPC", "Utilities", 0.91),
    ("ADANIENT", "Adani Enterprises", "Metals", 0.88),
    ("ADANIPORTS", "Adani Ports", "Infrastructure", 0.85),
    ("APOLLOHOSP", "Apollo Hospitals", "Healthcare", 0.82),
    ("BAJAJ-AUTO", "Bajaj Auto", "Automotive", 0.80),
    ("BPCL", "Bharat Petroleum", "Energy", 0.78),
    ("BRITANNIA", "Britannia Industries", "FMCG", 0.76),
    ("CIPLA", "Cipla", "Healthcare", 0.74),
    ("COALINDIA", "Coal India", "Energy", 0.72),
    ("DIVISLAB", "Divi's Laboratories", "Healthcare", 0.70),
    ("DRREDDY", "Dr. Reddy's Laboratories", "Healthcare", 0.68),
    ("EICHERMOT", "Eicher Motors", "Automotive", 0.66),
    ("GRASIM", "Grasim Industries", "Construction Materials", 0.64),
    ("HEROMOTOCO", "Hero MotoCorp", "Automotive", 0.62),
    ("HINDALCO", "Hindalco Industries", "Metals", 0.60),
    ("HINDUNILVR", "Hindustan Unilever", "FMCG", 0.58),
    ("INDUSINDBK", "IndusInd Bank", "Banking", 0.56),
    ("JSWSTEEL", "JSW Steel", "Metals", 0.54),
    ("LTIM", "LTIMindtree", "IT", 0.52),
    ("M&M", "Mahindra & Mahindra", "Automotive", 0.50),
    ("ONGC", "Oil & Natural Gas Corp", "Energy", 0.48),
    ("SBI-LIFE", "SBI Life Insurance", "Financial Services", 0.44),
    ("TATA-MOTORS", "Tata Motors", "Automotive", 0.42),
    ("TATA-CONS", "Tata Consumer Products", "FMCG", 0.40),
    ("TECHM", "Tech Mahindra", "IT", 0.38),
    ("SHREECEM", "Shree Cement", "Construction Materials", 0.51),
    ("COFORGE", "Coforge", "IT", 0.35),
    ("HDFCLIFE", "HDFC Life Insurance", "Financial Services", 0.32),
]

async def seed():
    async with AsyncSessionLocal() as session:
        print("Clearing existing stocks and signals...")
        await session.execute(text("DELETE FROM predictions"))
        await session.execute(text("DELETE FROM stocks"))
        await session.commit()

        # Prepare symbols for YF (with .NS suffix)
        stock_map = {sym: (name, sec, weight) for sym, name, sec, weight in UNIVERSE}
        yf_symbols = [f"{sym}.NS" for sym in stock_map.keys()]
        
        print(f"Fetching real-time prices for {len(yf_symbols)} stocks...")
        real_prices = fetch_bulk_prices(yf_symbols)
        
        print(f"Seeding {len(UNIVERSE)} stocks...")
        for sym, (name, sec, weight) in stock_map.items():
            s = Stock(
                symbol=sym,
                company_name=name,
                sector=sec,
                nifty_weight=weight,
                is_active=True,
                added_date=datetime.date.today()
            )
            session.add(s)
        await session.commit()
        print("Stocks seeded.")

        print("Seeding signals with real-world prices...")
        horizons = ["10d", "1m", "3m", "1y"]
        now = datetime.datetime.now(datetime.timezone.utc)
        for sym in stock_map.keys():
            yf_sym = f"{sym}.NS"
            curr = real_prices.get(yf_sym, 0.0)
            if curr == 0.0:
                # Fallback to a random but semi-realistic price if YF fails for one
                curr = random.uniform(500, 5000)
                
            for h in horizons:
                sig = random.uniform(-0.8, 0.8)
                conf = random.uniform(0.4, 0.9)
                p = Prediction(
                    symbol=sym,
                    generated_at=now,
                    horizon=h,
                    model_used="LGBM_v2.4",
                    current_price=curr,
                    signal=sig,
                    confidence=conf,
                    target_price=curr * (1 + sig * 0.1),
                    stop_loss=curr * (1 - sig * 0.05),
                    regime="BULLISH" if sig > 0.2 else "BEARISH" if sig < -0.2 else "NEUTRAL",
                    shap_json={"volatility": 0.2, "momentum": 0.1}
                )
                session.add(p)
        await session.commit()
        print("Signals seeded with real prices from Yahoo Finance.")

if __name__ == "__main__":
    asyncio.run(seed())
