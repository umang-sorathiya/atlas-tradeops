from __future__ import annotations

from fastapi import APIRouter

from services.shared.store import DEFAULT_USER_ID, get_store

from ..models import AccountOut, DashboardSummary

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummary)
def dashboard_summary():
    store = get_store()
    accounts = store.list_accounts(DEFAULT_USER_ID)
    strategies = store.list_strategies(DEFAULT_USER_ID)

    connected = [a for a in accounts if a.status == "connected"]
    total_equity = sum(a.equity for a in connected)
    # equity-weighted average daily P&L across connected accounts
    if total_equity > 0:
        total_daily_pnl_pct = sum(a.equity * a.daily_pnl_pct for a in connected) / total_equity
    else:
        total_daily_pnl_pct = 0.0

    return DashboardSummary(
        kill_switch_engaged=store.get_kill_switch(),
        total_equity=total_equity,
        total_daily_pnl_pct=total_daily_pnl_pct,
        connected_accounts=len(connected),
        live_strategies=len([s for s in strategies if s.status == "live"]),
        accounts=[
            AccountOut(
                id=a.id,
                label=a.label,
                broker=a.broker,
                asset=a.asset,
                status=a.status,
                live_trading_enabled=a.live_trading_enabled,
                equity=a.equity,
                daily_pnl_pct=a.daily_pnl_pct,
            )
            for a in accounts
        ],
    )
