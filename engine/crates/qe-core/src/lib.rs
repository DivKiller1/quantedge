//! QuantEdge universal trading domain.
//!
//! This crate is deliberately small in Milestone 1. It establishes stable types that
//! later Rust crates (backtest, portfolio, risk, execution and venue adapters) can share.

use rust_decimal::Decimal;
use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum AssetClass {
    Equity, Etf, Fx, Crypto, Commodity, Rates, FixedIncome, Volatility, Prediction,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum InstrumentType {
    Stock, Etf, SpotFx, CryptoSpot, Perpetual, Future, Option, Bond, Index, PredictionContract,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct InstrumentId(pub String);

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct Instrument {
    pub id: InstrumentId,
    pub symbol: String,
    pub asset_class: AssetClass,
    pub instrument_type: InstrumentType,
    pub venue: String,
    pub quote_currency: String,
    pub tick_size: Decimal,
    pub lot_size: Decimal,
    pub multiplier: Decimal,
    pub underlying_id: Option<InstrumentId>,
    pub expiry: Option<String>,
    pub strike: Option<Decimal>,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum EventType {
    Trade, Quote, Bar, OrderBook, CorporateAction, Funding, OpenInterest, News, Macro,
    Signal, Target, RiskDecision, Order, Fill, Position, Balance, Health,
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn asset_classes_are_distinct() {
        assert_ne!(AssetClass::Equity, AssetClass::Crypto);
    }
}
