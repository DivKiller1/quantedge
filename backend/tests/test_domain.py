import unittest
from datetime import datetime, timezone

from app.domain.events import EventType, MarketEvent
from app.domain.instruments import AssetClass, Instrument, InstrumentType, Venue


class DomainTests(unittest.TestCase):
    def test_equity_instrument(self):
        instrument = Instrument("NSE:RELIANCE", "RELIANCE", AssetClass.EQUITY, InstrumentType.STOCK, Venue("NSE", "Asia/Kolkata", "IN"), "INR")
        self.assertEqual(instrument.instrument_id, "NSE:RELIANCE")

    def test_option_requires_underlying(self):
        with self.assertRaises(ValueError):
            Instrument("X", "X", AssetClass.EQUITY, InstrumentType.OPTION, Venue("NSE"), "INR")

    def test_event_requires_aware_timestamp(self):
        with self.assertRaises(ValueError):
            MarketEvent(EventType.BAR, datetime(2026, 1, 1), "test")
        event = MarketEvent(EventType.BAR, datetime.now(timezone.utc), "test")
        self.assertEqual(event.event_type, EventType.BAR)


if __name__ == "__main__":
    unittest.main()
