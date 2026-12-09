from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from trading_core.models import MarketBar, OrderRequest


@dataclass
class BrokerConnector(ABC):
    account_id: str
    credentials_ref: str

    @abstractmethod
    async def fetch_latest_bar(self, symbol: str, timeframe: str) -> MarketBar:
        raise NotImplementedError

    @abstractmethod
    async def place_order(self, order: OrderRequest) -> dict:
        raise NotImplementedError


@dataclass
class PaperBrokerConnector(BrokerConnector):
    orders: list[OrderRequest] = field(default_factory=list)

    async def fetch_latest_bar(self, symbol: str, timeframe: str) -> MarketBar:
        raise NotImplementedError("Paper connector expects injected market data.")

    async def place_order(self, order: OrderRequest) -> dict:
        self.orders.append(order)
        return {
            "broker_order_id": f"paper-{len(self.orders)}",
            "status": "accepted",
            "symbol": order.symbol,
            "action": order.action,
            "quantity": order.quantity,
        }
