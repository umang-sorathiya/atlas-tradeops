from __future__ import annotations

from fastapi import APIRouter

from services.shared.store import DEFAULT_USER_ID, get_store

from ..models import TradeOut

router = APIRouter(prefix="/trades", tags=["trades"])


@router.get("", response_model=list[TradeOut])
def list_trades():
    store = get_store()
    return [
        TradeOut(
            id=t.id,
            account_label=t.account_label,
            strategy_name=t.strategy_name,
            side=t.side,
            asset=t.asset,
            size=t.size,
            price=t.price,
            pnl=t.pnl,
            executed_at=t.executed_at,
        )
        for t in store.list_trades(DEFAULT_USER_ID)
    ]
