# QuantEdge Architecture Roadmap

## M1 - Foundation (this branch)
Universal domain, Rust workspace, deterministic backtest, tests, architecture docs.

## M2 - Instrument master + data contracts
Persistent universal instruments, provider-symbol mapping, calendars, normalized bars/quotes/trades and provenance.

## M3 - Rust backtest core
Event-driven simulator, accounting invariants, fill/cost models, Python binding/service boundary.

## M4 - Portfolio + independent risk
Targets, allocation, exposure aggregation, pre-trade limits, drawdown/circuit breakers, kill-switch state machine.

## M5 - Paper OMS + reconciliation
Order lifecycle, idempotency, simulated fills, broker-truth reconciliation and restart recovery.

## M6 - Asset plugins
Equity, futures, FX, crypto/perpetuals, options, rates/fixed-income and prediction-market mechanics.

## M7 - Validation/MLOps
Walk-forward evidence reports, model registry, drift, champion/challenger and rollback.

## M8 - Venue adapters + controlled live
Capability-tested adapters, shadow mode, limited capital and progressive scaling gates.
