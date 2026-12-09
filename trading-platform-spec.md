# Multi-Account Automated Trading Strategy Platform — Project Specification

## 1. Overview

Build a web platform that lets a user define trading strategies, connect multiple broker/exchange accounts (MT5 for Gold/XAUUSD, Binance-compatible exchanges for BTC/crypto), backtest those strategies against historical data, and — once approved — run them **live and automatically** across all connected accounts simultaneously. A single dashboard shows aggregated performance across every connected account instead of checking each one individually.

**Phase 1 (MVP):** Single-user, built for the founder's own accounts.
**Phase 2 (SaaS):** Same architecture extended to multi-tenant so it can be sold/offered to other traders.

Design the system from day one with multi-tenancy in mind (separate user_id scoping on every table/API call) even though Phase 1 only has one real user — this avoids a rewrite later.

---

## 2. Core Features

- Strategy builder/editor supporting **3 strategy types**:
  1. Indicator-based rules (RSI, Moving Averages, MACD, Bollinger Bands, etc.) via a visual/JSON rule builder
  2. Custom script strategies (user writes logic in a sandboxed scripting environment)
  3. ML/AI-based signal strategies (plug in a trained model that outputs buy/sell/hold signals)
- Multi-account connection manager (add/remove MT5 and exchange accounts via API keys/tokens — never raw passwords where avoidable)
- Backtesting engine — run any strategy against historical OHLCV data before it's allowed to go live
- One-click "Enable Live Trading" toggle per strategy, per account, per asset
- Unified dashboard: P&L, win rate, drawdown, open positions — aggregated across all accounts AND drillable per-account
- Trade log / audit trail for every order placed
- Global and per-account **kill switch** (instantly halt all live trading)
- Alerts (email/Telegram/webhook) on strategy errors, disconnections, or risk-limit breaches

---

## 3. System Architecture

Use **4 separate services** rather than one monolith — this matters because live trade execution must never be blocked by web traffic, deploys, or dashboard load:

```
┌─────────────────┐      ┌──────────────────┐      ┌───────────────────────┐
│  Frontend (Web)  │◄────►│  Backend API      │◄────►│  Database (Postgres)  │
│  Next.js         │      │  Node.js/FastAPI  │      │  via Supabase         │
└─────────────────┘      └──────────────────┘      └───────────────────────┘
                                    │
                                    ▼
                          ┌──────────────────┐
                          │  Message Queue     │
                          │  Redis / RabbitMQ  │
                          └──────────────────┘
                                    │
                                    ▼
                        ┌────────────────────────┐
                        │  Execution Engine        │
                        │  (Python, runs 24/7 on   │
                        │   a VPS, NOT serverless) │
                        │  - Strategy runner        │
                        │  - Backtester             │
                        │  - Broker connectors      │
                        │  - Risk manager           │
                        └────────────────────────┘
```

### 3.1 Frontend
- **Next.js** (matches existing skillset) + Tailwind
- Pages: Dashboard (aggregated results), Strategies (create/edit/backtest), Accounts (connect/manage), Trade Log, Settings/Risk Limits
- Real-time updates via WebSocket/Supabase Realtime for live P&L

### 3.2 Backend API
- **FastAPI (Python)** recommended over Node here — same language as the execution engine and backtester, which avoids duplicating strategy logic in two languages
- Handles: auth, CRUD for strategies/accounts/users, triggers backtests, sends commands (start/stop/enable-live) to the execution engine via the queue
- Auth + primary DB via **Supabase** (Postgres, already familiar to you)

### 3.3 Execution Engine (the core, must run 24/7)
- Standalone Python service, deployed on a VPS (not Vercel/serverless — needs to run continuously and, for MT5, needs a persistent connection)
- Responsibilities: pull live market data → run strategy logic → generate signal → pass through risk manager → place order on the correct broker connector → log result → push update back via queue/WebSocket
- Must run backtests and live trades through the **exact same strategy code path** so backtest results are trustworthy

### 3.4 Database (Postgres via Supabase)
Key tables: `users`, `accounts` (encrypted credentials, broker type, asset), `strategies` (type, config/code, owner), `strategy_account_links` (which strategy runs on which account, live/paused), `trades` (full order history), `backtest_results`, `risk_limits`.

### 3.5 Message Queue
Redis (simplest) or RabbitMQ — decouples "user clicked enable live trading" (API) from "engine actually starts trading" (execution engine), so a web deploy/restart never interrupts a live position.

---

## 4. Strategy Engine Design

Build one common interface all 3 strategy types implement, e.g.:

```python
class Strategy:
    def on_bar(self, market_data) -> Signal:  # returns BUY / SELL / HOLD / CLOSE
        ...
```

- **Indicator-based**: rules stored as JSON/config, evaluated with a library like `pandas-ta` or `ta-lib`
- **Custom script**: user-submitted Python snippet executed in a sandboxed subprocess/container (never `eval()` directly — use restricted execution, e.g. `RestrictedPython` or a Docker sandbox, to prevent malicious/broken code from taking down the engine)
- **ML-based**: strategy wraps a serialized model (e.g. `.pkl`/ONNX) and calls `.predict()` on each new bar

This common interface is what makes backtesting and live trading share code.

---

## 5. Backtesting Module

- Use an event-driven backtester (e.g. `backtrader`, `vectorbt`, or a custom loop) so it behaves like live trading (bar-by-bar), not just a vectorized shortcut — avoids look-ahead bias
- Historical data sources: exchange APIs (ccxt has built-in OHLCV fetch for BTC), and a market data provider or broker history export for Gold/XAUUSD
- Output: equity curve, win rate, max drawdown, Sharpe ratio, trade list — shown before any live toggle is enabled

---

## 6. Broker / Exchange Integration

### Gold (MT5 / XAUUSD)
MT5 has no native REST API, so pick one:
- **Option A (recommended for speed):** [MetaApi.cloud](https://metaapi.cloud) — gives a REST/WebSocket API over MT5 accounts, supports multiple accounts, handles the terminal-connection headache for you
- **Option B (more control, more work):** run MT5 terminals on a Windows VPS, with a bridge Expert Advisor (MQL5) that communicates with your Python engine via a local socket or file, one terminal instance per account

### BTC / Crypto
- Use **ccxt** (Python) — unified API across Binance and other exchanges, native multi-account support (just different API key/secret pairs), well documented, actively maintained

---

## 7. Security & Credential Management

- **Never** store account passwords in plaintext. Prefer:
  - Exchange API keys scoped to **trade-only, withdrawal disabled**
  - For MT5 via MetaApi, use their token-based auth, not raw broker password where possible
- Encrypt all stored credentials at rest (e.g. `pgcrypto` in Postgres, or an app-level AES layer with keys in a secrets manager — not in `.env` committed to git)
- Rate-limit and log every API key usage for anomaly detection

---

## 8. Risk Management & Safety Controls (non-negotiable for live trading)

- Per-account max position size / max daily loss limit, enforced by the execution engine *before* every order (not just at the UI level)
- Global kill switch — one action stops all live trading across all accounts instantly
- Auto-pause a strategy if it errors or if broker connection drops (fail closed, not open)
- Paper-trading/live toggle must default to OFF for any newly added account or strategy

---

## 9. Deployment

- Frontend: Vercel (Next.js)
- Backend API: Vercel/Render/Railway (fine to be serverless-friendly since it's just CRUD + queue trigger)
- Execution Engine: a small VPS (e.g. DigitalOcean/Hetzner) running as a systemd service or Docker container — must be always-on, not serverless
- Database: Supabase (managed Postgres)

---

## 10. Suggested Tech Stack Summary

| Layer | Choice |
|---|---|
| Frontend | Next.js + Tailwind |
| Backend API | FastAPI (Python) |
| Execution Engine | Python (same codebase as backtester) |
| Database | Postgres via Supabase |
| Queue | Redis |
| Crypto integration | ccxt |
| Gold/MT5 integration | MetaApi.cloud (or MQL5 bridge EA) |
| Backtesting | vectorbt / backtrader |

---

## 11. Phased Roadmap

1. **MVP (personal use):** 1 strategy type (indicator-based) + BTC only via ccxt + backtester + manual live toggle for your own accounts
2. **Add Gold/MT5** integration via MetaApi
3. **Add custom-script and ML strategy types**
4. **Add risk manager + kill switch + alerts**
5. **Multi-tenancy:** proper auth/signup, per-user billing, onboarding flow → sellable SaaS
