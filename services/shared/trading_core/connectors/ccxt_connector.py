from __future__ import annotations

from dataclasses import dataclass

from trading_core.connectors.base import BrokerConnector
from trading_core.models import MarketBar, OrderRequest


@dataclass
class CcxtConnector(BrokerConnector):
    exchange_id: str = "binance"

    async def fetch_latest_bar(self, symbol: str, timeframe: str) -> MarketBar:
        raise NotImplementedError("Wire ccxt OHLCV fetching in the exchange adapter.")

    async def place_order(self, order: OrderRequest) -> dict:
        raise NotImplementedError("Wire ccxt create_order after encrypted credentials are available.")
