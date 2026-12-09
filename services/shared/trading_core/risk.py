from __future__ import annotations

from .models import AccountState, OrderRequest, RiskLimits, Signal, SignalAction, TradeDecision


class RiskManager:
    def __init__(self, limits: RiskLimits):
        self.limits = limits

    def evaluate(
        self,
        signal: Signal,
        account: AccountState,
        symbol: str,
        quantity: float,
        price: float,
        strategy_id=None,
    ) -> TradeDecision:
        if signal.action == SignalAction.HOLD:
            return TradeDecision(False, "hold_signal")

        if account.kill_switch_active:
            return TradeDecision(False, "kill_switch_active")

        if self.limits.paper_trading_only and account.live_enabled:
            return TradeDecision(False, "paper_trading_only")

        if not account.live_enabled and signal.action != SignalAction.CLOSE:
            return TradeDecision(False, "live_trading_disabled")

        if account.daily_pnl <= -abs(self.limits.max_daily_loss):
            return TradeDecision(False, "max_daily_loss_reached")

        if account.open_positions >= self.limits.max_open_positions and signal.action != SignalAction.CLOSE:
            return TradeDecision(False, "max_open_positions_reached")

        notional = abs(quantity * price)
        if notional > self.limits.max_position_notional:
            return TradeDecision(False, "max_position_notional_exceeded")

        return TradeDecision(
            True,
            "approved",
            OrderRequest(
                user_id=account.user_id,
                account_id=account.account_id,
                strategy_id=strategy_id,
                symbol=symbol,
                action=signal.action,
                quantity=quantity,
            ),
        )
