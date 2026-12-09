from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

StrategyType = Literal["indicator", "custom_script", "ml_model"]
StrategyStatus = Literal["paused", "paper", "live"]
BrokerKind = Literal["ccxt_binance", "mt5_metaapi"]


class StrategyCreate(BaseModel):
    name: str
    type: StrategyType
    asset: str
    config: dict[str, Any] = Field(default_factory=dict)


class StrategyOut(BaseModel):
    id: str
    name: str
    type: StrategyType
    status: StrategyStatus
    asset: str
    created_at: str
    last_backtest_return_pct: float | None = None
    last_backtest_max_drawdown_pct: float | None = None


class BacktestRequest(BaseModel):
    timeframe: str = "1h"
    lookback_bars: int = 500
    starting_equity: float = 10_000.0


class AccountCredentials(BaseModel):
    api_key: str | None = None
    api_secret: str | None = None
    meta_api_token: str | None = None


class AccountCreate(BaseModel):
    label: str
    broker: BrokerKind
    credentials: AccountCredentials
    asset: str = "BTC/USDT"


class AccountOut(BaseModel):
    id: str
    label: str
    broker: BrokerKind
    asset: str
    status: Literal["connected", "disconnected", "error"]
    live_trading_enabled: bool
    equity: float
    daily_pnl_pct: float


class TradeOut(BaseModel):
    id: str
    account_label: str
    strategy_name: str
    side: Literal["buy", "sell"]
    asset: str
    size: float
    price: float
    pnl: float
    executed_at: str


class LiveToggleCommand(BaseModel):
    strategy_id: str
    account_id: str
    live: bool


class KillSwitchCommand(BaseModel):
    engaged: bool


class DashboardSummary(BaseModel):
    kill_switch_engaged: bool
    total_equity: float
    total_daily_pnl_pct: float
    connected_accounts: int
    live_strategies: int
    accounts: list[AccountOut]
