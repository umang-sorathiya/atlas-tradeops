"""Gold/XAUUSD connector -- Phase 2, intentionally NOT wired up yet.

MT5 has no native REST API, so this class is meant to be filled in with
one of:

  1. MetaApi.cloud (recommended to start): a hosted service that exposes
     MT5 accounts over REST/WebSocket. Package: `metaapi-cloud-sdk` on
     PyPI. You'd authenticate with METAAPI_TOKEN (see .env.example) and a
     per-account MetaApi account id, then use their streaming quotes API
     for get_ohlcv and their trade API for place_order.
  2. A self-hosted bridge: MT5 terminal(s) on a Windows VPS running a
     bridge Expert Advisor (MQL5) that talks to this process over a local
     socket or file, one terminal instance per account.

Deliberately left raising NotImplementedError rather than a guessed-at
MetaApi integration, because that SDK's exact call signatures should be
checked against its current docs at implementation time rather than
assumed -- get the real docs open before writing this class for real,
and test against a demo MT5 account before ever pointing it at a funded
one.
"""

from __future__ import annotations

import pandas as pd

from .base import AccountBalance, BrokerConnector, OrderResult


class MetaApiConnector(BrokerConnector):
    def __init__(self, meta_api_token: str, account_id: str, paper: bool = True) -> None:
        self.meta_api_token = meta_api_token
        self.account_id = account_id
        self.paper = paper

    async def connect(self) -> None:
        raise NotImplementedError(
            "Phase 2: wire up metaapi-cloud-sdk here. Connect to the "
            "MetaApi account matching self.account_id and wait for it to "
            "be deployed/connected before returning."
        )

    async def get_ohlcv(self, symbol: str, timeframe: str = "1h", limit: int = 500) -> pd.DataFrame:
        raise NotImplementedError(
            "Phase 2: fetch historical candles via MetaApi's history "
            "storage or streaming API and return the same "
            "open/high/low/close/volume DataFrame shape as CcxtConnector."
        )

    async def get_balance(self) -> AccountBalance:
        raise NotImplementedError("Phase 2: read account balance via MetaApi's account information API.")

    async def place_order(self, symbol: str, side: str, size: float) -> OrderResult:
        raise NotImplementedError(
            "Phase 2: place a market order via MetaApi's trade API. Test "
            "on a demo account extensively before this ever touches a "
            "funded one."
        )

    async def close(self) -> None:
        raise NotImplementedError("Phase 2: close the MetaApi connection/streaming session.")
