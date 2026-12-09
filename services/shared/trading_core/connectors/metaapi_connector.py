from __future__ import annotations

from dataclasses import dataclass

from trading_core.connectors.base import BrokerConnector
from trading_core.models import MarketBar, OrderRequest


@dataclass
class MetaApiConnector(BrokerConnector):
    region: str = "new-york"

    async def fetch_latest_bar(self, symbol: str, timeframe: str) -> MarketBar:
        raise NotImplementedError("Wire MetaApi market data subscriptions here.")

    async def place_order(self, order: OrderRequest) -> dict:
        raise NotImplementedError("Wire MetaApi trade execution after account deployment is ready.")
