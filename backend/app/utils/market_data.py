import requests
from datetime import datetime, time, timedelta
import pytz
import time as time_sleep
import random

# Constants for Indian Market
IST = pytz.timezone('Asia/Kolkata')
MARKET_OPEN = time(9, 15)
MARKET_CLOSE = time(15, 30)

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
    'Accept': 'application/json, text/plain, */*',
    'Origin': 'https://finance.yahoo.com',
    'Referer': 'https://finance.yahoo.com/'
}

def is_market_open() -> bool:
    """Checks if the Indian Market (NSE/BSE) is currently open."""
    now_ist = datetime.now(IST)
    if now_ist.weekday() > 4:
        return False
    current_time = now_ist.time()
    return MARKET_OPEN <= current_time <= MARKET_CLOSE

def get_market_status_label() -> str:
    """Returns a human-readable market status."""
    if is_market_open():
        return "Live"
    return "Market Closed"

def fetch_real_time_price(symbol: str) -> float | None:
    """Fetches price directly from Yahoo Chart API to bypass library blocks."""
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?interval=1d&range=5d"
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        if response.status_code == 200:
            data = response.json()
            result = data.get('chart', {}).get('result', [])
            if result:
                indicators = result[0].get('indicators', {}).get('quote', [{}])[0]
                close_prices = indicators.get('close', [])
                # Get the last non-null close price
                for p in reversed(close_prices):
                    if p is not None:
                        return round(float(p), 2)
    except Exception as e:
        print(f"Error fetching {symbol}: {e}")
    return None

def fetch_bulk_prices(symbols: list[str]) -> dict[str, float]:
    """Fetches prices symbol by symbol using direct API calls."""
    prices = {}
    print(f"Starting direct sequential fetch for {len(symbols)} symbols...")
    for sym in symbols:
        price = fetch_real_time_price(sym)
        if price:
            prices[sym] = price
            print(f"Fetched {sym}: {price}")
        else:
            prices[sym] = 0.0
            print(f"Failed {sym}")
        # Very small delay just to be safe
        time_sleep.sleep(random.uniform(0.05, 0.2))
    return prices
