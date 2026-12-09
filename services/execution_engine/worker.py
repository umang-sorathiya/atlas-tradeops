"""Always-on worker: for every strategy armed live on an account, pull
the latest market data, evaluate the strategy, run it through the risk
manager, and place an order if allowed. Run with --once for a single
pass (useful for testing), or with no flags for a long-running loop.

This must run as its own process (systemd service / Docker container on
a VPS), never as a serverless function -- see the project spec's
deployment section for why.
"""

from __future__ import annotations

import argparse
import asyncio
import logging
import sys
import time
from pathlib import Path

# Allow `python services/execution_engine/worker.py` to work directly,
# in addition to `python -m services.execution_engine.worker`.
REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from services.execution_engine import config  # noqa: E402
from services.shared.store import get_store  # noqa: E402
from services.shared.trading_core.brokers.ccxt_connector import CcxtConnector  # noqa: E402
from services.shared.trading_core.risk_manager import RiskManager  # noqa: E402
from services.shared.trading_core.strategy import Signal, build_strategy  # noqa: E402

logging.basicConfig(level=config.LOG_LEVEL)
logger = logging.getLogger("atlas.execution_engine")


def _resolve_credentials(account) -> dict:
    """Decrypts account.credential_ref back into usable API key/secret.

    Not implemented -- see the matching TODO in
    services/api/app/routers/accounts.py. Both sides of this need to
    agree on the same encryption scheme before any live account can
    actually be traded.
    """
    raise NotImplementedError(
        f"No credential decryption wired up yet for account {account.id}. "
        "See services/api/app/routers/accounts.py for the TODO."
    )


async def _evaluate_and_maybe_trade(strategy_id: str, account_id: str, risk_manager: RiskManager) -> None:
    store = get_store()
    strategy_record = store.get_strategy(strategy_id)
    account_record = store.get_account(account_id)

    if strategy_record is None or account_record is None:
        logger.warning("Live link references missing strategy/account (%s, %s)", strategy_id, account_id)
        return

    if account_record.broker != "ccxt_binance":
        logger.info(
            "Skipping %s on %s: only ccxt_binance accounts are wired up in Phase 1 (MT5 is Phase 2).",
            strategy_record.name,
            account_record.label,
        )
        return

    try:
        credentials = _resolve_credentials(account_record)
    except NotImplementedError as exc:
        logger.warning(str(exc))
        return

    connector = CcxtConnector(
        api_key=credentials["api_key"],
        api_secret=credentials["api_secret"],
        paper=config.PAPER_TRADING_DEFAULT,
    )

    try:
        await connector.connect()
        history = await connector.get_ohlcv(account_record.asset, timeframe="1h", limit=200)
        balance = await connector.get_balance()

        strategy = build_strategy(strategy_record.type, strategy_record.config)
        signal = strategy.on_bar(history)

        if signal == Signal.HOLD:
            logger.debug("%s -> HOLD on %s", strategy_record.name, account_record.label)
            return

        # NOTE: position sizing and real daily-P&L tracking are not
        # implemented in this MVP -- proposed_position_value and
        # daily_pnl_pct below are placeholders. Wire up real position
        # tracking (e.g. from connector.get_open_positions(), once added
        # to BrokerConnector) before trusting this with real capital.
        proposed_position_value = balance.equity * 0.1
        daily_pnl_pct = account_record.daily_pnl_pct

        decision = risk_manager.check_order(
            account_equity=balance.equity,
            proposed_position_value=proposed_position_value,
            daily_pnl_pct=daily_pnl_pct,
        )
        if not decision.allowed:
            logger.warning("Risk manager blocked order for %s: %s", account_record.label, decision.reason)
            return

        side = "buy" if signal == Signal.BUY else "sell"
        size = proposed_position_value / max(history["close"].iloc[-1], 1e-9)
        order = await connector.place_order(account_record.asset, side, size)

        store.record_trade(
            user_id=account_record.user_id,
            account_id=account_record.id,
            account_label=account_record.label,
            strategy_id=strategy_record.id,
            strategy_name=strategy_record.name,
            side=side,
            asset=account_record.asset,
            size=order.filled_size,
            price=order.filled_price,
            pnl=0.0,  # realized P&L is computed on the closing trade, not the opening one
        )
        logger.info("Placed %s order for %s on %s", side, strategy_record.name, account_record.label)
    finally:
        await connector.close()


async def run_once() -> None:
    store = get_store()
    if store.get_kill_switch():
        logger.warning("Kill switch is engaged -- skipping this evaluation pass entirely.")
        return

    risk_manager = RiskManager(kill_switch_check=store.get_kill_switch)
    live_links = store.list_live_links()
    if not live_links:
        logger.info("No strategies are currently armed live on any account.")
        return

    await asyncio.gather(
        *(
            _evaluate_and_maybe_trade(link.strategy_id, link.account_id, risk_manager)
            for link in live_links
        )
    )


async def run_forever() -> None:
    logger.info("Execution engine starting. Poll interval: %ss", config.POLL_INTERVAL_SECONDS)
    while True:
        started = time.monotonic()
        try:
            await run_once()
        except Exception:  # noqa: BLE001 - one bad pass must not kill the worker
            logger.exception("Unhandled error during evaluation pass")
        elapsed = time.monotonic() - started
        await asyncio.sleep(max(0.0, config.POLL_INTERVAL_SECONDS - elapsed))


def main() -> None:
    parser = argparse.ArgumentParser(description="Atlas TradeOps execution engine")
    parser.add_argument("--once", action="store_true", help="Run a single evaluation pass and exit")
    args = parser.parse_args()

    if args.once:
        asyncio.run(run_once())
    else:
        try:
            asyncio.run(run_forever())
        except KeyboardInterrupt:
            logger.info("Shutting down.")


if __name__ == "__main__":
    main()
