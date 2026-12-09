"""Common interface every broker/exchange connector implements.

Both the backtester (via historical get_ohlcv) and the execution engine
(via live get_ohlcv + place_order) depend only on this interface, never
on a specific broker's SDK directly -- that's what lets one strategy run
unmodified across a Binance account and, later, an MT5 account.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

import pandas as pd


@dataclass
class OrderResult:
    order_id: str
    filled_price: float
    filled_size: float
    side: str  # "buy" | "sell"
    raw: dict | None = None


@dataclass
class AccountBalance:
    equity: float
    available: float
    currency: str = "USDT"


class BrokerConnector(ABC):
    @abstractmethod
    async def connect(self) -> None: ...

    @abstractmethod
    async def get_ohlcv(self, symbol: str, timeframe: str = "1h", limit: int = 500) -> pd.DataFrame:
        """Return a DataFrame indexed by timestamp with columns
        open, high, low, close, volume, oldest first."""
        ...

    @abstractmethod
    async def get_balance(self) -> AccountBalance: ...

    @abstractmethod
    async def place_order(self, symbol: str, side: str, size: float) -> OrderResult:
        """side is 'buy' or 'sell'. Market orders only in the MVP."""
        ...

    @abstractmethod
    async def close(self) -> None:
        """Release any open connections/sessions."""
        ...
