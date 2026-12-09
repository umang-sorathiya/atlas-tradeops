"""Risk checks that run *before* every order, live or paper.

This is intentionally the last gate before `BrokerConnector.place_order`
is ever called -- a strategy bug or bad signal can't bypass it. The
kill switch state itself must live somewhere shared across processes
(Redis/Postgres), not just in this instance's memory, since the API
process sets it and the execution engine process reads it. Pass a
`kill_switch_check` callable wired to that shared store.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass


@dataclass
class RiskDecision:
    allowed: bool
    reason: str


class RiskManager:
    def __init__(
        self,
        max_position_pct: float = 0.25,
        max_daily_loss_pct: float = 5.0,
        kill_switch_check: Callable[[], bool] | None = None,
    ) -> None:
        """
        max_position_pct: largest fraction of account equity a single
            position may represent (0.25 = 25%).
        max_daily_loss_pct: if the account is down more than this percent
            since the start of the trading day, block new entries.
        kill_switch_check: callable returning True if the global kill
            switch is currently engaged (should read shared state, e.g.
            Redis, so it reflects the API's /commands/kill-switch calls).
        """
        self.max_position_pct = max_position_pct
        self.max_daily_loss_pct = max_daily_loss_pct
        self._kill_switch_check = kill_switch_check or (lambda: False)

    def check_order(
        self,
        account_equity: float,
        proposed_position_value: float,
        daily_pnl_pct: float,
    ) -> RiskDecision:
        if self._kill_switch_check():
            return RiskDecision(False, "Global kill switch is engaged")

        if account_equity <= 0:
            return RiskDecision(False, "Account equity is zero or negative")

        if daily_pnl_pct <= -abs(self.max_daily_loss_pct):
            return RiskDecision(
                False, f"Daily loss limit reached ({daily_pnl_pct:.2f}% <= "
                f"-{self.max_daily_loss_pct:.2f}%)"
            )

        position_pct = proposed_position_value / account_equity
        if position_pct > self.max_position_pct:
            return RiskDecision(
                False,
                f"Position size {position_pct:.1%} exceeds max "
                f"{self.max_position_pct:.1%} of equity",
            )

        return RiskDecision(True, "ok")
