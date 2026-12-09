from __future__ import annotations

from fastapi import APIRouter, HTTPException

from services.shared.store import get_store

from ..models import KillSwitchCommand, LiveToggleCommand
from ..queue import publish_command

router = APIRouter(prefix="/commands", tags=["commands"])


@router.post("/live-toggle")
def live_toggle(body: LiveToggleCommand):
    store = get_store()
    if store.get_strategy(body.strategy_id) is None:
        raise HTTPException(status_code=404, detail="Strategy not found")
    if store.get_account(body.account_id) is None:
        raise HTTPException(status_code=404, detail="Account not found")

    if body.live and store.get_strategy(body.strategy_id).last_backtest is None:
        raise HTTPException(
            status_code=400,
            detail="Run a backtest for this strategy before enabling live trading.",
        )

    link = store.set_live_toggle(body.strategy_id, body.account_id, body.live)
    published = publish_command("live_toggle", {
        "strategy_id": body.strategy_id,
        "account_id": body.account_id,
        "live": body.live,
    })
    return {
        "strategy_id": link.strategy_id,
        "account_id": link.account_id,
        "live": link.live,
        "delivered_to_engine": published,
    }


@router.post("/kill-switch")
def kill_switch(body: KillSwitchCommand):
    store = get_store()
    store.set_kill_switch(body.engaged)
    published = publish_command("kill_switch", {"engaged": body.engaged})
    return {"engaged": body.engaged, "delivered_to_engine": published}
