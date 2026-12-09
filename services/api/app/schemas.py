from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field

from trading_core import BrokerType, StrategyType


class StrategyCreate(BaseModel):
    name: str = Field(min_length=3, max_length=120)
    strategy_type: StrategyType
    asset: str = Field(min_length=3, max_length=32)
    config: dict[str, Any] = Field(default_factory=dict)


class StrategyRecord(StrategyCreate):
    id: UUID
    user_id: UUID
    created_at: datetime
    live_enabled: bool = False


class AccountCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    broker_type: BrokerType
    asset: str = Field(min_length=3, max_length=32)
    credentials_ref: str = Field(min_length=3, max_length=160)
    paper_trading: bool = True


class AccountRecord(AccountCreate):
    id: UUID
    user_id: UUID
    created_at: datetime
    status: str = "paused"


class StrategyAccountLinkCreate(BaseModel):
    strategy_id: UUID
    account_id: UUID
    asset: str
    live_enabled: bool = False


class StrategyAccountLinkRecord(StrategyAccountLinkCreate):
    id: UUID
    user_id: UUID
    created_at: datetime


class BacktestRequest(BaseModel):
    starting_equity: float = Field(default=100_000, gt=0)
    risk_fraction: float = Field(default=0.08, gt=0, le=1)


class BacktestResponse(BaseModel):
    strategy_id: UUID
    starting_equity: float
    ending_equity: float
    total_return_pct: float
    win_rate_pct: float
    max_drawdown_pct: float
    trade_count: int
    equity_curve: list[float]


class LiveToggleRequest(BaseModel):
    strategy_id: UUID
    account_id: UUID
    asset: str
    enabled: bool = False


class KillSwitchRequest(BaseModel):
    enabled: bool = True
    account_id: UUID | None = None


class QueuedCommand(BaseModel):
    command_id: UUID
    user_id: UUID
    command_type: str
    payload: dict[str, Any]
    queued_at: datetime


class DashboardMetric(BaseModel):
    label: str
    value: str
    delta: str
    trend: str


class DashboardAccount(BaseModel):
    id: UUID
    name: str
    broker: str
    asset: str
    equity: str
    pnl: str
    exposure: str
    status: str
    live_enabled: bool


class DashboardStrategy(BaseModel):
    id: UUID
    name: str
    type: str
    assets: str
    accounts: int
    status: str
    win_rate: str
    drawdown: str
    last_signal: str


class TradeLogRecord(BaseModel):
    time: str
    account: str
    strategy: str
    side: str
    symbol: str
    size: str
    price: str
    pnl: str


class RiskSettings(BaseModel):
    global_live_enabled: bool
    paper_trading_default: bool
    kill_switch_enabled: bool
    daily_loss_pct: int
    max_position_pct: int


class DashboardResponse(BaseModel):
    metrics: list[DashboardMetric]
    equity_curve: list[int]
    accounts: list[DashboardAccount]
    strategies: list[DashboardStrategy]
    trades: list[TradeLogRecord]
    risk: RiskSettings
    recent_commands: list[QueuedCommand]
