# Changelog

## QuantEdge V1 Foundation - Milestone 1

### Added
- Universal Python domain types for asset classes, instrument types, venues and market events.
- Rust workspace under `engine/` with the initial `qe-core` crate.
- Deterministic historical bar backtester with `buy_hold` and `sma_cross` strategies.
- Unit tests for domain invariants and deterministic simulation.
- Architecture milestone and migration roadmap documentation.

### Changed
- Backtest queue processing now uses stored `price_bars`; fabricated random metrics were removed.
- Backtest request validation reflects the honest Milestone 1 contract.
- Backtest UI now shows supported strategies and real result metrics instead of calling the backend a stub.
- README now documents the hybrid Python/Rust architecture and test commands.

### Known limitations
- The deterministic backtester currently supports exactly one symbol, bar data and long/cash strategies.
- Rust compilation was not executed in the build environment because the Rust toolchain was unavailable there.
- Frontend production build could not be completed in the build environment because dependency installation exceeded the execution window; no `node_modules` are included in the deliverable.
