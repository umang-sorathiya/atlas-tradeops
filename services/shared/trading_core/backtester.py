"""Event-driven backtester.

Deliberately bar-by-bar (not a vectorized shortcut) so a strategy only
ever sees data up to and including the current bar -- the same
constraint it has live. This is what makes backtest results trustworthy
enough to gate the "allow live trading" toggle.

Simplifications explicit in this MVP (tighten before trusting this with
real capital):
- Long/flat only, no shorting.
- Fills assumed at the bar's close price, no slippage model.
- Sharpe ratio is un-annualized (per-bar), meant for relative comparison
  between strategies, not as an industry-standard annualized figure.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from .strategy import Signal, Strategy


@dataclass
class TradeRecord:
    entry_time: pd.Timestamp
    exit_time: pd.Timestamp
    entry_price: float
    exit_price: float
    pnl: float
    pnl_pct: float


@dataclass
class BacktestResult:
    total_return_pct: float
    max_drawdown_pct: float
    win_rate_pct: float
    sharpe_ratio: float
    trade_count: int
    trades: list[TradeRecord] = field(default_factory=list)
    equity_curve: list[float] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "total_return_pct": round(self.total_return_pct, 3),
            "max_drawdown_pct": round(self.max_drawdown_pct, 3),
            "win_rate_pct": round(self.win_rate_pct, 3),
            "sharpe_ratio": round(self.sharpe_ratio, 3),
            "trade_count": self.trade_count,
            "trades": [
                {
                    "entry_time": t.entry_time.isoformat(),
                    "exit_time": t.exit_time.isoformat(),
                    "entry_price": t.entry_price,
                    "exit_price": t.exit_price,
                    "pnl": round(t.pnl, 4),
                    "pnl_pct": round(t.pnl_pct, 4),
                }
                for t in self.trades
            ],
            "equity_curve": [round(e, 4) for e in self.equity_curve],
        }


def run_backtest(
    strategy: Strategy,
    ohlcv: pd.DataFrame,
    starting_equity: float = 10_000.0,
    fee_pct: float = 0.001,
) -> BacktestResult:
    if not {"open", "high", "low", "close", "volume"}.issubset(ohlcv.columns):
        raise ValueError("ohlcv must have open, high, low, close, volume columns")

    equity = starting_equity
    equity_curve: list[float] = []
    peak_equity = starting_equity
    max_drawdown_pct = 0.0

    position_open = False
    entry_price = 0.0
    entry_time: pd.Timestamp | None = None
    trades: list[TradeRecord] = []
    bar_returns: list[float] = []

    start_index = max(strategy.min_history_bars, 2)

    for i in range(start_index, len(ohlcv)):
        history = ohlcv.iloc[: i + 1]
        bar = ohlcv.iloc[i]
        signal = strategy.on_bar(history)

        prev_equity = equity

        if signal == Signal.BUY and not position_open:
            entry_price = float(bar["close"]) * (1 + fee_pct)
            entry_time = ohlcv.index[i]
            position_open = True

        elif signal == Signal.SELL and position_open:
            exit_price = float(bar["close"]) * (1 - fee_pct)
            pnl_pct = (exit_price - entry_price) / entry_price
            pnl = equity * pnl_pct
            equity += pnl
            trades.append(
                TradeRecord(
                    entry_time=entry_time,  # type: ignore[arg-type]
                    exit_time=ohlcv.index[i],
                    entry_price=entry_price,
                    exit_price=exit_price,
                    pnl=pnl,
                    pnl_pct=pnl_pct * 100,
                )
            )
            position_open = False

        # mark-to-market unrealized P&L for the equity curve while a
        # position is open, without realizing/logging a trade
        if position_open:
            unrealized_pct = (float(bar["close"]) - entry_price) / entry_price
            mark_equity = equity * (1 + unrealized_pct)
        else:
            mark_equity = equity

        equity_curve.append(mark_equity)
        peak_equity = max(peak_equity, mark_equity)
        drawdown_pct = (mark_equity - peak_equity) / peak_equity * 100
        max_drawdown_pct = min(max_drawdown_pct, drawdown_pct)

        if prev_equity:
            bar_returns.append((mark_equity - prev_equity) / prev_equity)

    # close out any still-open position at the final bar so the reported
    # return reflects mark-to-market reality
    if position_open and entry_time is not None:
        final_close = float(ohlcv.iloc[-1]["close"]) * (1 - fee_pct)
        pnl_pct = (final_close - entry_price) / entry_price
        pnl = equity * pnl_pct
        equity += pnl
        trades.append(
            TradeRecord(
                entry_time=entry_time,
                exit_time=ohlcv.index[-1],
                entry_price=entry_price,
                exit_price=final_close,
                pnl=pnl,
                pnl_pct=pnl_pct * 100,
            )
        )

    total_return_pct = (equity - starting_equity) / starting_equity * 100
    winning_trades = [t for t in trades if t.pnl > 0]
    win_rate_pct = (len(winning_trades) / len(trades) * 100) if trades else 0.0

    if len(bar_returns) > 1:
        returns_series = pd.Series(bar_returns)
        std = returns_series.std()
        sharpe_ratio = float(returns_series.mean() / std) if std else 0.0
    else:
        sharpe_ratio = 0.0

    return BacktestResult(
        total_return_pct=total_return_pct,
        max_drawdown_pct=max_drawdown_pct,
        win_rate_pct=win_rate_pct,
        sharpe_ratio=sharpe_ratio,
        trade_count=len(trades),
        trades=trades,
        equity_curve=equity_curve,
    )
