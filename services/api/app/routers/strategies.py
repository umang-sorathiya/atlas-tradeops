from __future__ import annotations

import numpy as np
import pandas as pd
from fastapi import APIRouter, HTTPException

from services.shared.store import DEFAULT_USER_ID, get_store
from services.shared.trading_core.backtester import run_backtest
from services.shared.trading_core.strategy import build_strategy

from ..models import BacktestRequest, StrategyCreate, StrategyOut

router = APIRouter(prefix="/strategies", tags=["strategies"])


def _to_out(record) -> StrategyOut:
    last_bt = record.last_backtest or {}
    return StrategyOut(
        id=record.id,
        name=record.name,
        type=record.type,
        status=record.status,
        asset=record.asset,
        created_at=record.created_at,
        last_backtest_return_pct=last_bt.get("total_return_pct"),
        last_backtest_max_drawdown_pct=last_bt.get("max_drawdown_pct"),
    )


@router.get("", response_model=list[StrategyOut])
def list_strategies():
    store = get_store()
    return [_to_out(s) for s in store.list_strategies(DEFAULT_USER_ID)]


@router.post("", response_model=StrategyOut)
def create_strategy(body: StrategyCreate):
    store = get_store()
    record = store.create_strategy(
        user_id=DEFAULT_USER_ID, name=body.name, type_=body.type, asset=body.asset, config=body.config
    )
    return _to_out(record)


def _synthetic_ohlcv(bars: int, seed: int) -> pd.DataFrame:
    """Placeholder price history so `POST /strategies/{id}/backtests` is
    runnable end-to-end without exchange credentials configured yet.
    Swap this for a real `CcxtConnector.get_ohlcv(...)` call once an
    account is connected -- see services/shared/trading_core/brokers.
    """
    rng = np.random.default_rng(seed)
    steps = rng.normal(loc=0.0002, scale=0.01, size=bars)
    close = 60_000 * np.exp(np.cumsum(steps))
    high = close * (1 + rng.uniform(0, 0.004, size=bars))
    low = close * (1 - rng.uniform(0, 0.004, size=bars))
    open_ = np.roll(close, 1)
    open_[0] = close[0]
    volume = rng.uniform(50, 500, size=bars)
    index = pd.date_range(end=pd.Timestamp.now(tz="UTC"), periods=bars, freq="h")
    return pd.DataFrame(
        {"open": open_, "high": high, "low": low, "close": close, "volume": volume}, index=index
    )


@router.post("/{strategy_id}/backtests")
def run_strategy_backtest(strategy_id: str, body: BacktestRequest):
    store = get_store()
    record = store.get_strategy(strategy_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Strategy not found")

    strategy = build_strategy(record.type, record.config)
    ohlcv = _synthetic_ohlcv(body.lookback_bars, seed=hash(strategy_id) % (2**32))

    try:
        result = run_backtest(strategy, ohlcv, starting_equity=body.starting_equity)
    except NotImplementedError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    result_dict = result.to_dict()
    store.save_backtest_result(strategy_id, result_dict)
    return result_dict
