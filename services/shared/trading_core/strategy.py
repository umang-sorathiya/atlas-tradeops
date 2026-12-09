"""Strategy interface shared by the backtester and the live execution engine.

Both call the exact same `Strategy.on_bar` implementation so a backtest
result is actually representative of what live trading will do. A
strategy only ever returns an intent (BUY / SELL / HOLD) -- it never
places orders itself; that stays the job of the backtester / execution
engine + RiskManager, so position sizing and risk limits can't be
bypassed by strategy code.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from enum import Enum
from typing import Any

import pandas as pd

from . import indicators as ind


class Signal(str, Enum):
    BUY = "buy"
    SELL = "sell"
    HOLD = "hold"


class Strategy(ABC):
    """Base interface every strategy type implements."""

    #: Minimum number of historical bars required before on_bar can produce
    #: a meaningful (non-HOLD) signal.
    min_history_bars: int = 30

    def __init__(self, config: dict[str, Any] | None = None) -> None:
        self.config = config or {}

    @abstractmethod
    def on_bar(self, history: pd.DataFrame) -> Signal:
        """Given OHLCV history up to and including the current bar
        (columns: open, high, low, close, volume; no look-ahead), return
        the strategy's intent for this bar."""
        raise NotImplementedError


def _crossed_up(prev_diff: float, curr_diff: float) -> bool:
    return prev_diff <= 0 < curr_diff


def _crossed_down(prev_diff: float, curr_diff: float) -> bool:
    return prev_diff >= 0 > curr_diff


class IndicatorStrategy(Strategy):
    """Rule-based strategy driven by a named preset + parameters.

    MVP presets: rsi_reversion, ema_cross, macd_momentum. This is the only
    strategy type wired up end-to-end in Phase 1 -- see CustomScriptStrategy
    and MLStrategy below for what Phase 3 adds on top of the same interface.
    """

    min_history_bars = 60

    def on_bar(self, history: pd.DataFrame) -> Signal:
        preset = self.config.get("preset", "rsi_reversion")
        if len(history) < self.min_history_bars:
            return Signal.HOLD

        if preset == "rsi_reversion":
            return self._rsi_reversion(history)
        if preset == "ema_cross":
            return self._ema_cross(history)
        if preset == "macd_momentum":
            return self._macd_momentum(history)

        raise ValueError(f"Unknown indicator preset: {preset!r}")

    def _rsi_reversion(self, history: pd.DataFrame) -> Signal:
        period = int(self.config.get("rsi_period", 14))
        oversold = float(self.config.get("rsi_oversold", 30))
        overbought = float(self.config.get("rsi_overbought", 70))

        rsi_series = ind.rsi(history["close"], period)
        prev_rsi, curr_rsi = rsi_series.iloc[-2], rsi_series.iloc[-1]

        if prev_rsi >= oversold > curr_rsi:
            return Signal.HOLD  # still falling, wait for the actual cross back up
        if prev_rsi < oversold <= curr_rsi:
            return Signal.BUY
        if prev_rsi < overbought <= curr_rsi:
            return Signal.SELL
        return Signal.HOLD

    def _ema_cross(self, history: pd.DataFrame) -> Signal:
        fast_period = int(self.config.get("ema_fast", 9))
        slow_period = int(self.config.get("ema_slow", 21))

        fast = ind.ema(history["close"], fast_period)
        slow = ind.ema(history["close"], slow_period)
        diff = fast - slow

        prev_diff, curr_diff = diff.iloc[-2], diff.iloc[-1]
        if _crossed_up(prev_diff, curr_diff):
            return Signal.BUY
        if _crossed_down(prev_diff, curr_diff):
            return Signal.SELL
        return Signal.HOLD

    def _macd_momentum(self, history: pd.DataFrame) -> Signal:
        fast = int(self.config.get("macd_fast", 12))
        slow = int(self.config.get("macd_slow", 26))
        signal_period = int(self.config.get("macd_signal", 9))

        macd_line, signal_line, _ = ind.macd(history["close"], fast, slow, signal_period)
        diff = macd_line - signal_line

        prev_diff, curr_diff = diff.iloc[-2], diff.iloc[-1]
        if _crossed_up(prev_diff, curr_diff):
            return Signal.BUY
        if _crossed_down(prev_diff, curr_diff):
            return Signal.SELL
        return Signal.HOLD


class CustomScriptStrategy(Strategy):
    """Phase 2+: user-submitted script strategies.

    Not wired up yet. When implemented, user code must run inside a
    sandbox (e.g. RestrictedPython or a subprocess/container with no
    filesystem or network access) -- never a raw eval() of user input,
    since this process also holds live broker credentials.
    """

    def on_bar(self, history: pd.DataFrame) -> Signal:
        raise NotImplementedError(
            "Custom-script strategies are Phase 2. Wire up a sandboxed "
            "execution environment before enabling this strategy type."
        )


class MLStrategy(Strategy):
    """Phase 2+: strategy wrapping a trained model's predict() call.

    Not wired up yet -- add model loading (e.g. ONNX/pickle) and feature
    construction here, keeping the same on_bar(history) -> Signal contract.
    """

    def on_bar(self, history: pd.DataFrame) -> Signal:
        raise NotImplementedError(
            "ML-based strategies are Phase 2. Load a model and implement "
            "feature extraction before enabling this strategy type."
        )


def build_strategy(strategy_type: str, config: dict[str, Any] | None = None) -> Strategy:
    """Factory used by both the backtester and the execution engine so
    neither has to know about every concrete Strategy subclass."""
    registry: dict[str, type[Strategy]] = {
        "indicator": IndicatorStrategy,
        "custom_script": CustomScriptStrategy,
        "ml_model": MLStrategy,
    }
    try:
        strategy_cls = registry[strategy_type]
    except KeyError as exc:
        raise ValueError(f"Unknown strategy type: {strategy_type!r}") from exc
    return strategy_cls(config)
