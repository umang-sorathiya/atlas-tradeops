# Atlas TradeOps

Multi-account automated trading strategy platform scaffold based on the project spec. The repo is split into a Next.js operations console, a FastAPI control plane, and a standalone Python execution engine that shares strategy/backtest/risk code.

## Structure

- `src/app`: Next.js + Tailwind frontend.
- `services/api`: FastAPI service for strategies, accounts, backtests, and execution commands.
- `services/execution_engine`: Always-on worker skeleton for live strategy evaluation.
- `services/shared/trading_core`: Shared strategy interface, indicator engine, backtester, risk manager, and broker connectors.
- `infra/supabase/schema.sql`: Postgres/Supabase schema with `user_id` scoping and RLS policies.

## Frontend

```powershell
npm.cmd install
npm.cmd run dev
```

Open `http://localhost:3000`.

## API

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r services\api\requirements.txt
.\.venv\Scripts\python.exe -m uvicorn services.api.app.main:app --reload --port 8000
```

Useful endpoints:

- `GET /health`
- `GET /strategies`
- `POST /strategies`
- `POST /strategies/{strategy_id}/backtests`
- `GET /accounts`
- `POST /accounts`
- `POST /commands/live-toggle`
- `POST /commands/kill-switch`

## Execution Engine

```powershell
.\.venv\Scripts\python.exe -m pip install -r services\execution_engine\requirements.txt
.\.venv\Scripts\python.exe services\execution_engine\worker.py --once
```

Run without `--once` for the long-running worker loop.

## Local Queue

```powershell
docker compose up -d redis
```

## Safety Defaults

- New strategies and accounts default to paper/paused.
- The API keeps `user_id` scoped on every record.
- Live trading commands are queued instead of executed directly by the web service.
- Risk checks run inside the execution path before order placement.
- Broker credentials are represented as vault references; do not commit raw keys or passwords.

## Status: what's real vs. stubbed right now

Tested end-to-end and working:
- Frontend builds clean (`tsc --noEmit` and `eslint` both pass).
- API: health check, strategy CRUD, dashboard summary, kill-switch/live-toggle commands.
- Backtester: `POST /strategies/{id}/backtests` runs a real event-driven backtest (indicator strategies: RSI reversion, EMA cross, MACD momentum) against synthetic OHLCV data and returns real metrics.
- Execution engine `--once` pass runs cleanly with zero live links.

Deliberately NOT wired up yet (by design, not oversight):
1. **Account credential encryption** (`services/api/app/routers/accounts.py`) — `POST /accounts` returns `501` until `CREDENTIAL_ENCRYPTION_KEY` is set *and* real encryption (e.g. `cryptography`'s Fernet) replaces the placeholder. This was left unimplemented on purpose rather than pretending to store secrets safely without actually doing it.
2. **MT5/Gold connector** (`services/shared/trading_core/brokers/mt5_connector.py`) — Phase 2. Needs MetaApi.cloud (or a bridge EA) wired up against its current docs.
3. **Real position tracking** in the execution engine — `daily_pnl_pct` and position sizing are placeholders; wire up `get_open_positions()` before trusting signals with real capital.
4. **Supabase persistence** — everything currently runs on the in-memory store in `services/shared/store.py`, which is **per-process**: the API and execution engine won't see each other's data until `SupabaseStore` (same method signatures) replaces it, backed by `infra/supabase/schema.sql`.
5. Custom-script and ML strategy types raise `NotImplementedError` on purpose — sandboxing user code safely is a real task, not a one-liner.

Suggested build order: wire up Supabase persistence → credential encryption → connect one real Binance testnet account end-to-end → only then look at MT5/Gold.

