from __future__ import annotations

from fastapi import APIRouter, HTTPException

from services.shared.store import get_store

router = APIRouter(prefix="/backtests", tags=["backtests"])


@router.get("/{strategy_id}")
def get_backtest_result(strategy_id: str):
    """Fetch the most recent stored backtest result for a strategy.
    To run a new backtest, POST /strategies/{strategy_id}/backtests instead
    -- that's where the actual backtester call happens."""
    store = get_store()
    record = store.get_strategy(strategy_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Strategy not found")
    if record.last_backtest is None:
        raise HTTPException(status_code=404, detail="No backtest has been run for this strategy yet")
    return record.last_backtest
