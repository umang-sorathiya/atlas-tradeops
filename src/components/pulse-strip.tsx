import type { TradingAccount } from "@/lib/types";

const BROKER_LABEL: Record<TradingAccount["broker"], string> = {
  ccxt_binance: "BINANCE",
  mt5_metaapi: "MT5",
};

function statusDotClass(status: TradingAccount["status"], live: boolean) {
  if (status !== "connected") return "bg-fg-faint";
  if (live) return "bg-signal-green dot-live";
  return "bg-signal-amber";
}

export function PulseStrip({ accounts }: { accounts: TradingAccount[] }) {
  return (
    <div className="panel overflow-x-auto">
      <div className="flex min-w-max divide-x divide-line">
        {accounts.map((acc) => {
          const pnlPositive = acc.dailyPnlPct >= 0;
          return (
            <div key={acc.id} className="flex w-56 flex-col gap-2 px-4 py-3">
              <div className="flex items-center justify-between">
                <span className="font-mono text-[10px] tracking-wide text-fg-muted">
                  {BROKER_LABEL[acc.broker]}
                </span>
                <span
                  className={`h-2 w-2 rounded-full ${statusDotClass(acc.status, acc.liveTradingEnabled)}`}
                />
              </div>
              <p className="truncate text-sm font-medium text-fg">{acc.label}</p>
              <div className="flex items-baseline justify-between">
                <span className="mono-tabular text-sm text-fg">
                  {acc.status === "connected"
                    ? `$${acc.equity.toLocaleString(undefined, { maximumFractionDigits: 0 })}`
                    : "—"}
                </span>
                {acc.status === "connected" && (
                  <span
                    className={`mono-tabular text-xs ${
                      pnlPositive ? "text-signal-green" : "text-signal-red"
                    }`}
                  >
                    {pnlPositive ? "+" : ""}
                    {acc.dailyPnlPct.toFixed(2)}%
                  </span>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
