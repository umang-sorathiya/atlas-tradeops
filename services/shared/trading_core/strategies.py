from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence
from statistics import mean

from .models import MarketBar, Signal, SignalAction, StrategyConfig, StrategyType


class Strategy(ABC):
    def __init__(self, config: StrategyConfig):
        self.config = config
        self._history: list[MarketBar] = []

    def on_bar(self, market_data: MarketBar) -> Signal:
        self._history.append(market_data)
        return self.evaluate(self._history)

    @abstractmethod
    def evaluate(self, history: Sequence[MarketBar]) -> Signal:
        raise NotImplementedError


class IndicatorRuleStrategy(Strategy):
    def evaluate(self, history: Sequence[MarketBar]) -> Signal:
        rule = self.config.config.get("rule", {})
        indicator = str(rule.get("indicator", "rsi")).lower()

        if indicator == "rsi":
            period = int(rule.get("period", 14))
            lower = float(rule.get("buy_below", 30))
            upper = float(rule.get("sell_above", 70))
            value = rsi([bar.close for bar in history], period)

            if value is None:
                return Signal(SignalAction.HOLD, reason="warming_up")
            if value <= lower:
                return Signal(SignalAction.BUY, confidence=0.72, reason=f"rsi_{value:.2f}_below_{lower}")
            if value >= upper:
                return Signal(SignalAction.SELL, confidence=0.72, reason=f"rsi_{value:.2f}_above_{upper}")
            return Signal(SignalAction.HOLD, reason=f"rsi_{value:.2f}_neutral")

        if indicator == "moving_average_cross":
            fast = int(rule.get("fast", 9))
            slow = int(rule.get("slow", 21))
            closes = [bar.close for bar in history]
            if len(closes) < slow + 1:
                return Signal(SignalAction.HOLD, reason="warming_up")
            fast_now = sma(closes[-fast:])
            slow_now = sma(closes[-slow:])
            fast_prev = sma(closes[-fast - 1 : -1])
            slow_prev = sma(closes[-slow - 1 : -1])
            if fast_prev <= slow_prev and fast_now > slow_now:
                return Signal(SignalAction.BUY, confidence=0.68, reason="ma_bull_cross")
            if fast_prev >= slow_prev and fast_now < slow_now:
                return Signal(SignalAction.SELL, confidence=0.68, reason="ma_bear_cross")
            return Signal(SignalAction.HOLD, reason="ma_neutral")

        return Signal(SignalAction.HOLD, reason=f"unsupported_indicator_{indicator}")


class ScriptStrategy(Strategy):
    def evaluate(self, history: Sequence[MarketBar]) -> Signal:
        script_id = self.config.config.get("script_id", "unconfigured")
        return Signal(SignalAction.HOLD, reason=f"script_strategy_requires_sandbox:{script_id}")


class MLModelStrategy(Strategy):
    def evaluate(self, history: Sequence[MarketBar]) -> Signal:
        model_id = self.config.config.get("model_id", "unconfigured")
        return Signal(SignalAction.HOLD, reason=f"ml_strategy_requires_model_runtime:{model_id}")


def create_strategy(config: StrategyConfig) -> Strategy:
    if config.strategy_type == StrategyType.INDICATOR:
        return IndicatorRuleStrategy(config)
    if config.strategy_type == StrategyType.SCRIPT:
        return ScriptStrategy(config)
    if config.strategy_type == StrategyType.ML:
        return MLModelStrategy(config)
    raise ValueError(f"Unsupported strategy type: {config.strategy_type}")


def sma(values: Sequence[float]) -> float:
    return mean(values)


def rsi(values: Sequence[float], period: int) -> float | None:
    if len(values) <= period:
        return None

    deltas = [values[index] - values[index - 1] for index in range(1, len(values))]
    recent = deltas[-period:]
    gains = [delta for delta in recent if delta > 0]
    losses = [-delta for delta in recent if delta < 0]
    avg_gain = sum(gains) / period
    avg_loss = sum(losses) / period

    if avg_loss == 0:
        return 100.0

    relative_strength = avg_gain / avg_loss
    return 100 - (100 / (1 + relative_strength))
