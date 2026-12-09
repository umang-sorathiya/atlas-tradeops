"""Shared persistence layer used by both services/api and
services/execution_engine.

IMPORTANT: the in-memory fallback below only exists so the API can be
poked at locally (`GET /strategies`, etc.) before Supabase is configured.
It is per-process state -- the API process and the execution engine
process do NOT share memory, so the execution engine will never see
anything written through the in-memory fallback. Set SUPABASE_URL +
SUPABASE_SERVICE_ROLE_KEY in .env (see infra/supabase/schema.sql for the
table definitions) before running the two services together for real;
that's the only backend that's actually shared across processes.
"""

from __future__ import annotations

import itertools
import threading
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from typing import Any, Literal

DEFAULT_USER_ID = "local-dev-user"

_id_counter = itertools.count(1)


def _new_id(prefix: str) -> str:
    return f"{prefix}_{next(_id_counter):06d}"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class StrategyRecord:
    id: str
    user_id: str
    name: str
    type: Literal["indicator", "custom_script", "ml_model"]
    asset: str
    config: dict[str, Any]
    status: Literal["paused", "paper", "live"] = "paused"
    created_at: str = field(default_factory=_now)
    last_backtest: dict[str, Any] | None = None


@dataclass
class AccountRecord:
    id: str
    user_id: str
    label: str
    broker: Literal["ccxt_binance", "mt5_metaapi"]
    asset: str
    credential_ref: str  # never the raw secret -- see notes in routers/accounts.py
    status: Literal["connected", "disconnected", "error"] = "disconnected"
    live_trading_enabled: bool = False
    equity: float = 0.0
    daily_pnl_pct: float = 0.0


@dataclass
class StrategyAccountLink:
    strategy_id: str
    account_id: str
    live: bool = False


@dataclass
class TradeRecord:
    id: str
    user_id: str
    account_id: str
    account_label: str
    strategy_id: str
    strategy_name: str
    side: Literal["buy", "sell"]
    asset: str
    size: float
    price: float
    pnl: float
    executed_at: str = field(default_factory=_now)


class InMemoryStore:
    """Process-local fallback store. See module docstring for the caveat
    about cross-process visibility."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.strategies: dict[str, StrategyRecord] = {}
        self.accounts: dict[str, AccountRecord] = {}
        self.links: dict[tuple[str, str], StrategyAccountLink] = {}
        self.trades: dict[str, TradeRecord] = {}
        self.kill_switch_engaged = False

    # -- strategies --
    def list_strategies(self, user_id: str = DEFAULT_USER_ID) -> list[StrategyRecord]:
        return [s for s in self.strategies.values() if s.user_id == user_id]

    def create_strategy(self, user_id: str, name: str, type_: str, asset: str, config: dict) -> StrategyRecord:
        record = StrategyRecord(
            id=_new_id("strat"), user_id=user_id, name=name, type=type_, asset=asset, config=config
        )
        with self._lock:
            self.strategies[record.id] = record
        return record

    def get_strategy(self, strategy_id: str) -> StrategyRecord | None:
        return self.strategies.get(strategy_id)

    def save_backtest_result(self, strategy_id: str, result: dict) -> None:
        with self._lock:
            if strategy_id in self.strategies:
                self.strategies[strategy_id].last_backtest = result

    def set_strategy_status(self, strategy_id: str, status: str) -> None:
        with self._lock:
            if strategy_id in self.strategies:
                self.strategies[strategy_id].status = status

    # -- accounts --
    def list_accounts(self, user_id: str = DEFAULT_USER_ID) -> list[AccountRecord]:
        return [a for a in self.accounts.values() if a.user_id == user_id]

    def create_account(
        self, user_id: str, label: str, broker: str, asset: str, credential_ref: str
    ) -> AccountRecord:
        record = AccountRecord(
            id=_new_id("acc"),
            user_id=user_id,
            label=label,
            broker=broker,
            asset=asset,
            credential_ref=credential_ref,
        )
        with self._lock:
            self.accounts[record.id] = record
        return record

    def get_account(self, account_id: str) -> AccountRecord | None:
        return self.accounts.get(account_id)

    # -- strategy <-> account live links --
    def set_live_toggle(self, strategy_id: str, account_id: str, live: bool) -> StrategyAccountLink:
        key = (strategy_id, account_id)
        with self._lock:
            link = self.links.get(key) or StrategyAccountLink(strategy_id, account_id)
            link.live = live
            self.links[key] = link
            if account_id in self.accounts:
                self.accounts[account_id].live_trading_enabled = live
        return link

    def list_live_links(self) -> list[StrategyAccountLink]:
        return [link for link in self.links.values() if link.live]

    # -- trades --
    def list_trades(self, user_id: str = DEFAULT_USER_ID) -> list[TradeRecord]:
        trades = [t for t in self.trades.values() if t.user_id == user_id]
        return sorted(trades, key=lambda t: t.executed_at, reverse=True)

    def record_trade(self, **kwargs: Any) -> TradeRecord:
        record = TradeRecord(id=_new_id("trd"), **kwargs)
        with self._lock:
            self.trades[record.id] = record
        return record

    # -- kill switch --
    def get_kill_switch(self) -> bool:
        return self.kill_switch_engaged

    def set_kill_switch(self, engaged: bool) -> None:
        with self._lock:
            self.kill_switch_engaged = engaged


_store_singleton: InMemoryStore | None = None


def get_store() -> InMemoryStore:
    """Returns the process-local store.

    TODO (before running API + execution engine together for real):
    replace this with a SupabaseStore implementing the same methods,
    backed by the tables in infra/supabase/schema.sql, so both processes
    read/write the same data. Keep the method signatures identical so
    routers/worker code doesn't need to change.
    """
    global _store_singleton
    if _store_singleton is None:
        _store_singleton = InMemoryStore()
    return _store_singleton


def record_to_dict(record: Any) -> dict:
    return asdict(record)
