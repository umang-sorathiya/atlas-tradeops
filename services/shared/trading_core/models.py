from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from typing import Any
from uuid import UUID


class SignalAction(StrEnum):
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"
    CLOSE = "CLOSE"


class StrategyType(StrEnum):
    INDICATOR = "indicator"
    SCRIPT = "script"
    ML = "ml"


class BrokerType(StrEnum):
    CCXT = "ccxt"
    METAAPI = "metaapi"
    PAPER = "paper"


@dataclass(frozen=True)
class MarketBar:
    symbol: str
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float


@dataclass(frozen=True)
class Signal:
    action: SignalAction
    confidence: float = 1.0
    reason: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class StrategyConfig:
    id: UUID | None
    user_id: UUID
    name: str
    strategy_type: StrategyType
    asset: str
    config: dict[str, Any]


@dataclass(frozen=True)
class RiskLimits:
    max_position_notional: float
    max_daily_loss: float
    max_open_positions: int
    paper_trading_only: bool = True


@dataclass(frozen=True)
class AccountState:
    user_id: UUID
    account_id: UUID
    equity: float
    daily_pnl: float
    open_positions: int
    live_enabled: bool = False
    kill_switch_active: bool = False


@dataclass(frozen=True)
class OrderRequest:
    user_id: UUID
    account_id: UUID
    strategy_id: UUID | None
    symbol: str
    action: SignalAction
    quantity: float
    order_type: str = "market"
    client_order_id: str | None = None


@dataclass(frozen=True)
class TradeDecision:
    approved: bool
    reason: str
    order: OrderRequest | None = None
