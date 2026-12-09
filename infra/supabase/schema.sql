-- Atlas TradeOps -- Supabase/Postgres schema
--
-- Every table is scoped by user_id and has row-level security enabled,
-- even though Phase 1 only has one real user. This is what lets Phase 2
-- (multi-user SaaS) reuse this schema unchanged -- see the project spec.
--
-- Run this in the Supabase SQL editor, or via `supabase db push` /
-- `psql` against your project's connection string.

create extension if not exists "pgcrypto";

-- ---------------------------------------------------------------------
-- accounts: one row per connected broker/exchange account
-- ---------------------------------------------------------------------
create table if not exists accounts (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users (id) on delete cascade,
  label text not null,
  broker text not null check (broker in ('ccxt_binance', 'mt5_metaapi')),
  asset text not null,
  -- ciphertext only -- never store a raw API key/secret/password here.
  -- See services/api/app/routers/accounts.py for the encryption TODO.
  credential_ref text not null,
  status text not null default 'disconnected' check (status in ('connected', 'disconnected', 'error')),
  live_trading_enabled boolean not null default false,
  equity numeric not null default 0,
  daily_pnl_pct numeric not null default 0,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

alter table accounts enable row level security;

create policy "accounts_select_own" on accounts
  for select using (auth.uid() = user_id);
create policy "accounts_insert_own" on accounts
  for insert with check (auth.uid() = user_id);
create policy "accounts_update_own" on accounts
  for update using (auth.uid() = user_id);
create policy "accounts_delete_own" on accounts
  for delete using (auth.uid() = user_id);

-- ---------------------------------------------------------------------
-- strategies
-- ---------------------------------------------------------------------
create table if not exists strategies (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users (id) on delete cascade,
  name text not null,
  type text not null check (type in ('indicator', 'custom_script', 'ml_model')),
  asset text not null,
  config jsonb not null default '{}'::jsonb,
  status text not null default 'paused' check (status in ('paused', 'paper', 'live')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

alter table strategies enable row level security;

create policy "strategies_select_own" on strategies
  for select using (auth.uid() = user_id);
create policy "strategies_insert_own" on strategies
  for insert with check (auth.uid() = user_id);
create policy "strategies_update_own" on strategies
  for update using (auth.uid() = user_id);
create policy "strategies_delete_own" on strategies
  for delete using (auth.uid() = user_id);

-- ---------------------------------------------------------------------
-- strategy_account_links: which strategy is armed on which account
-- ---------------------------------------------------------------------
create table if not exists strategy_account_links (
  strategy_id uuid not null references strategies (id) on delete cascade,
  account_id uuid not null references accounts (id) on delete cascade,
  user_id uuid not null references auth.users (id) on delete cascade,
  live boolean not null default false,
  updated_at timestamptz not null default now(),
  primary key (strategy_id, account_id)
);

alter table strategy_account_links enable row level security;

create policy "links_select_own" on strategy_account_links
  for select using (auth.uid() = user_id);
create policy "links_upsert_own" on strategy_account_links
  for insert with check (auth.uid() = user_id);
create policy "links_update_own" on strategy_account_links
  for update using (auth.uid() = user_id);

-- ---------------------------------------------------------------------
-- backtest_results: full history, not just the latest per strategy
-- ---------------------------------------------------------------------
create table if not exists backtest_results (
  id uuid primary key default gen_random_uuid(),
  strategy_id uuid not null references strategies (id) on delete cascade,
  user_id uuid not null references auth.users (id) on delete cascade,
  total_return_pct numeric not null,
  max_drawdown_pct numeric not null,
  win_rate_pct numeric not null,
  sharpe_ratio numeric not null,
  trade_count integer not null,
  trades jsonb not null default '[]'::jsonb,
  equity_curve jsonb not null default '[]'::jsonb,
  created_at timestamptz not null default now()
);

alter table backtest_results enable row level security;

create policy "backtests_select_own" on backtest_results
  for select using (auth.uid() = user_id);
create policy "backtests_insert_own" on backtest_results
  for insert with check (auth.uid() = user_id);

-- ---------------------------------------------------------------------
-- trades: full execution audit trail
-- ---------------------------------------------------------------------
create table if not exists trades (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users (id) on delete cascade,
  account_id uuid not null references accounts (id) on delete cascade,
  strategy_id uuid not null references strategies (id) on delete cascade,
  side text not null check (side in ('buy', 'sell')),
  asset text not null,
  size numeric not null,
  price numeric not null,
  pnl numeric not null default 0,
  executed_at timestamptz not null default now()
);

alter table trades enable row level security;

create policy "trades_select_own" on trades
  for select using (auth.uid() = user_id);
create policy "trades_insert_own" on trades
  for insert with check (auth.uid() = user_id);

-- ---------------------------------------------------------------------
-- risk_limits: per-user overrides of the RiskManager defaults
-- ---------------------------------------------------------------------
create table if not exists risk_limits (
  user_id uuid primary key references auth.users (id) on delete cascade,
  max_position_pct numeric not null default 0.25,
  max_daily_loss_pct numeric not null default 5.0,
  kill_switch_engaged boolean not null default false,
  updated_at timestamptz not null default now()
);

alter table risk_limits enable row level security;

create policy "risk_limits_select_own" on risk_limits
  for select using (auth.uid() = user_id);
create policy "risk_limits_upsert_own" on risk_limits
  for insert with check (auth.uid() = user_id);
create policy "risk_limits_update_own" on risk_limits
  for update using (auth.uid() = user_id);

-- ---------------------------------------------------------------------
-- indexes
-- ---------------------------------------------------------------------
create index if not exists idx_accounts_user on accounts (user_id);
create index if not exists idx_strategies_user on strategies (user_id);
create index if not exists idx_trades_user_executed on trades (user_id, executed_at desc);
create index if not exists idx_backtests_strategy on backtest_results (strategy_id, created_at desc);
