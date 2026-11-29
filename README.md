# QuantEdge

QuantEdge is evolving from a local-first quantitative advisor into a universal, multi-market research and trading platform.

## Current architecture

- **Frontend:** Next.js / TypeScript
- **Application API & research:** FastAPI / Python
- **Operational data:** PostgreSQL + Redis
- **Production engine (new):** Rust workspace under `engine/`
- **Deployment:** Docker Compose

The migration is intentionally incremental: useful existing FastAPI/Next.js functionality remains operational while deterministic, safety-critical trading primitives move behind universal domain contracts and into Rust over successive milestones.

## Milestone 1

This branch establishes the V1 foundation:

- vendor-neutral asset/instrument/event domain primitives;
- Rust `qe-core` workspace foundation;
- deterministic historical bar backtesting (replacing fabricated random metrics);
- compatibility with the existing `/v1/backtest` queue API;
- unit tests for domain invariants and backtest determinism;
- architecture roadmap in `docs/architecture/`.

### Backtest strategies currently implemented

- `buy_hold`
- `sma_cross`

The V1 deterministic backtester intentionally requires exactly one symbol and stored `price_bars`. See `docs/architecture/MILESTONE_1.md` for explicit limitations and the migration path.

## Run with Docker

```bash
docker compose up --build
```

Then:

- API health: `http://localhost:8000/v1/health`
- Frontend: `http://localhost:3000`

## Backend tests

```bash
PYTHONPATH=backend python -m unittest discover -s backend/tests -v
```

## Rust engine

The Rust toolchain is not part of the Docker stack yet. With Rust installed locally:

```bash
cd engine
cargo test --workspace
```

## Roadmap

See [`docs/architecture/ROADMAP.md`](docs/architecture/ROADMAP.md).
