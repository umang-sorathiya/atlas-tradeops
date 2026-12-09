"""Crypto connector via ccxt -- one implementation covers Binance and any
other ccxt-supported exchange by changing `exchange_id`. Multi-account
support is just multiple instances of this class, each with its own
API key/secret pair; there is no shared state between them.
"""

from __future__ import annotations

import pandas as pd

try:
    import ccxt.async_support as ccxt  # type: ignore
except ImportError:  # pragma: no cover - surfaced clearly at runtime instead
    ccxt = None

from .base import AccountBalance, BrokerConnector, OrderResult


class CcxtConnector(BrokerConnector):
    def __init__(
        self,
        api_key: str,
        api_secret: str,
        exchange_id: str = "binance",
        paper: bool = True,
    ) -> None:
        if ccxt is None:
            raise ImportError(
                "ccxt is not installed. Run: pip install ccxt --break-system-packages"
            )
        exchange_cls = getattr(ccxt, exchange_id)
        self._exchange = exchange_cls(
            {
                "apiKey": api_key,
                "secret": api_secret,
                "enableRateLimit": True,
                "options": {"defaultType": "spot"},
            }
        )
        # Route orders to the exchange's testnet/sandbox while paper == True.
        # Binance and most ccxt exchanges support .set_sandbox_mode(True).
        self.paper = paper
        if paper and hasattr(self._exchange, "set_sandbox_mode"):
            self._exchange.set_sandbox_mode(True)

    async def connect(self) -> None:
        await self._exchange.load_markets()

    async def get_ohlcv(self, symbol: str, timeframe: str = "1h", limit: int = 500) -> pd.DataFrame:
        raw = await self._exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)
        df = pd.DataFrame(raw, columns=["timestamp", "open", "high", "low", "close", "volume"])
        df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms", utc=True)
        return df.set_index("timestamp")

    async def get_balance(self) -> AccountBalance:
        balance = await self._exchange.fetch_balance()
        usdt = balance.get("USDT", {})
        return AccountBalance(
            equity=float(usdt.get("total", 0) or 0),
            available=float(usdt.get("free", 0) or 0),
            currency="USDT",
        )

    async def place_order(self, symbol: str, side: str, size: float) -> OrderResult:
        if side not in ("buy", "sell"):
            raise ValueError("side must be 'buy' or 'sell'")
        order = await self._exchange.create_order(
            symbol=symbol, type="market", side=side, amount=size
        )
        return OrderResult(
            order_id=str(order.get("id")),
            filled_price=float(order.get("average") or order.get("price") or 0),
            filled_size=float(order.get("filled") or size),
            side=side,
            raw=order,
        )

    async def close(self) -> None:
        await self._exchange.close()
