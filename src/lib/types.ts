export type StrategyType = "indicator" | "custom_script" | "ml_model";

export type StrategyStatus = "paused" | "paper" | "live";

export interface Strategy {
  id: string;
  name: string;
  type: StrategyType;
  status: StrategyStatus;
  asset: string;
  createdAt: string;
  lastBacktestReturnPct?: number;
  lastBacktestMaxDrawdownPct?: number;
}

export type BrokerKind = "ccxt_binance" | "mt5_metaapi";

export interface TradingAccount {
  id: string;
  label: string;
  broker: BrokerKind;
  asset: string;
  status: "connected" | "disconnected" | "error";
  liveTradingEnabled: boolean;
  equity: number;
  dailyPnlPct: number;
}

export interface TradeLogEntry {
  id: string;
  accountLabel: string;
  strategyName: string;
  side: "buy" | "sell";
  asset: string;
  size: number;
  price: number;
  pnl: number;
  executedAt: string;
}

export interface DashboardSummary {
  killSwitchEngaged: boolean;
  totalEquity: number;
  totalDailyPnlPct: number;
  connectedAccounts: number;
  liveStrategies: number;
  accounts: TradingAccount[];
}
