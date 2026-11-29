# QuantEdge V1 - Milestone 1 Foundation

## Why this milestone exists

The original repository already has a useful FastAPI/Next.js application and research services. The migration therefore avoids a big-bang rewrite. Existing APIs remain usable while a universal multi-asset domain and a Rust production-engine workspace are introduced alongside them.

## Changes

1. Added vendor-neutral Python domain primitives for asset classes, instruments, venues and events.
2. Added the Rust `engine/` workspace and `qe-core` crate as the future home of deterministic production primitives.
3. Replaced fabricated/random backtest metrics with a deterministic historical bar backtester.
4. Kept the existing `/v1/backtest` queue API so the frontend does not need to change in this milestone.
5. Added unit tests for universal-domain invariants and deterministic backtesting.

## Backtest V1 limitations (explicit, not hidden)

- Exactly one symbol per run.
- Strategies: `buy_hold` and `sma_cross`.
- Uses bars already stored in `price_bars`.
- Long/cash only; no leverage, shorting, corporate-action engine, derivatives, FX translation or market-impact model yet.
- Costs are configurable fee + slippage basis points.

These limitations are preferable to returning invented performance. Later milestones move simulation into Rust and add asset-class-specific execution semantics.

## Migration rule

Legacy stock-facing tables/routes remain compatibility surfaces. New cross-asset functionality should depend on universal instrument IDs and event contracts rather than adding more assumptions to `Stock`/`symbol`.
