from datetime import datetime, timezone, timedelta

import yfinance as yf
from fastapi import APIRouter

router = APIRouter()

# Top Nifty 50 liquid symbols (NSE suffix for yfinance)
_NIFTY50_TICKERS = [
    "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS", "ICICIBANK.NS",
    "BHARTIARTL.NS", "LT.NS", "SBIN.NS", "KOTAKBANK.NS", "AXISBANK.NS",
    "WIPRO.NS", "BAJFINANCE.NS", "MARUTI.NS", "TITAN.NS", "ASIANPAINT.NS",
    "SUNPHARMA.NS", "ULTRACEMCO.NS", "NTPC.NS", "POWERGRID.NS", "ONGC.NS",
]


def _get_nse_calendar() -> list:
    events = []
    now = datetime.now(timezone.utc)
    cutoff = now + timedelta(days=90)

    try:
        for ticker_sym in _NIFTY50_TICKERS[:10]:  # limit yfinance calls
            try:
                t = yf.Ticker(ticker_sym)
                cal = t.calendar
                if cal is None:
                    continue
                # cal is a dict with keys like 'Earnings Date', 'Ex-Dividend Date' etc.
                symbol = ticker_sym.replace(".NS", "")

                ed = cal.get("Earnings Date")
                if ed is not None:
                    if hasattr(ed, "__iter__") and not isinstance(ed, str):
                        ed = list(ed)[0] if ed else None
                    if ed and hasattr(ed, "date"):
                        dt = datetime.combine(ed.date(), datetime.min.time()).replace(tzinfo=timezone.utc)
                        if now <= dt <= cutoff:
                            events.append({
                                "date": dt.date().isoformat(),
                                "title": f"{symbol} — Earnings",
                                "type": "Earnings",
                                "country": "India",
                            })

                exdiv = cal.get("Ex-Dividend Date")
                if exdiv is not None:
                    if hasattr(exdiv, "date"):
                        dt = datetime.combine(exdiv.date(), datetime.min.time()).replace(tzinfo=timezone.utc)
                        if now <= dt <= cutoff:
                            events.append({
                                "date": dt.date().isoformat(),
                                "title": f"{symbol} — Ex-Dividend",
                                "type": "Dividend",
                                "country": "India",
                            })
            except Exception:
                continue
    except Exception:
        pass

    events.sort(key=lambda e: e["date"])
    return events


@router.get("/", response_model=dict)
async def calendar():
    events = _get_nse_calendar()
    return {
        "data": events,
        "meta": {"count": len(events), "source": "yfinance", "window_days": 90},
        "errors": [],
    }
