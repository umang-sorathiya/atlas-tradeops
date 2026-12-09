import type { Strategy, TradingAccount, TradeLogEntry, DashboardSummary } from "./types";

export const DEMO_ACCOUNTS: TradingAccount[] = [
  {
    id: "acc_binance_main",
    label: "Binance · Main",
    broker: "ccxt_binance",
    asset: "BTC/USDT",
    status: "connected",
    liveTradingEnabled: false,
    equity: 1284.32,
    dailyPnlPct: 1.9,
  },
  {
    id: "acc_binance_secondary",
    label: "Binance · Secondary",
    broker: "ccxt_binance",
    asset: "BTC/USDT",
    status: "connected",
    liveTradingEnabled: false,
    equity: 642.1,
    dailyPnlPct: -0.6,
  },
  {
    id: "acc_mt5_gold",
    label: "MT5 · XAUUSD",
    broker: "mt5_metaapi",
    asset: "XAUUSD",
    status: "disconnected",
    liveTradingEnabled: false,
    equity: 0,
    dailyPnlPct: 0,
  },
];

export const DEMO_STRATEGIES: Strategy[] = [
  {
    id: "strat_rsi_reversion",
    name: "RSI Mean Reversion",
    type: "indicator",
    status: "paper",
    asset: "BTC/USDT",
    createdAt: "2026-06-18",
    lastBacktestReturnPct: 14.2,
    lastBacktestMaxDrawdownPct: -6.8,
  },
  {
    id: "strat_ema_cross",
    name: "EMA 9/21 Cross",
    type: "indicator",
    status: "paused",
    asset: "BTC/USDT",
    createdAt: "2026-06-29",
    lastBacktestReturnPct: 6.4,
    lastBacktestMaxDrawdownPct: -4.1,
  },
];

export const DEMO_TRADES: TradeLogEntry[] = [
  {
    id: "trd_1001",
    accountLabel: "Binance · Main",
    strategyName: "RSI Mean Reversion",
    side: "buy",
    asset: "BTC/USDT",
    size: 0.004,
    price: 61230.5,
    pnl: 0,
    executedAt: "2026-07-10T05:12:00Z",
  },
  {
    id: "trd_1000",
    accountLabel: "Binance · Main",
    strategyName: "RSI Mean Reversion",
    side: "sell",
    asset: "BTC/USDT",
    size: 0.004,
    price: 60810.0,
    pnl: -18.44,
    executedAt: "2026-07-09T22:04:00Z",
  },
];

export const DEMO_SUMMARY: DashboardSummary = {
  killSwitchEngaged: false,
  totalEquity: DEMO_ACCOUNTS.reduce((sum, a) => sum + a.equity, 0),
  totalDailyPnlPct: 0.9,
  connectedAccounts: DEMO_ACCOUNTS.filter((a) => a.status === "connected").length,
  liveStrategies: DEMO_STRATEGIES.filter((s) => s.status === "live").length,
  accounts: DEMO_ACCOUNTS,
};
