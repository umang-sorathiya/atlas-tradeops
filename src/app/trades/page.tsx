import { listTrades } from "@/lib/api";
import { DataTable, type Column } from "@/components/data-table";
import type { TradeLogEntry } from "@/lib/types";

export default async function TradesPage() {
  const trades = await listTrades();

  const columns: Column<TradeLogEntry>[] = [
    {
      header: "Time",
      render: (t) => (
        <span className="mono-tabular text-fg-muted">
          {new Date(t.executedAt).toLocaleString(undefined, {
            month: "short",
            day: "numeric",
            hour: "2-digit",
            minute: "2-digit",
          })}
        </span>
      ),
    },
    { header: "Account", render: (t) => <span className="text-fg-muted">{t.accountLabel}</span> },
    { header: "Strategy", render: (t) => <span className="text-fg-muted">{t.strategyName}</span> },
    {
      header: "Side",
      render: (t) => (
        <span className={t.side === "buy" ? "text-signal-green" : "text-signal-red"}>
          {t.side.toUpperCase()}
        </span>
      ),
    },
    { header: "Asset", render: (t) => <span className="mono-tabular text-fg">{t.asset}</span> },
    {
      header: "Size",
      align: "right",
      render: (t) => <span className="mono-tabular text-fg-muted">{t.size}</span>,
    },
    {
      header: "Price",
      align: "right",
      render: (t) => (
        <span className="mono-tabular text-fg">
          ${t.price.toLocaleString(undefined, { maximumFractionDigits: 2 })}
        </span>
      ),
    },
    {
      header: "P&L",
      align: "right",
      render: (t) => (
        <span
          className={`mono-tabular ${
            t.pnl > 0 ? "text-signal-green" : t.pnl < 0 ? "text-signal-red" : "text-fg-muted"
          }`}
        >
          {t.pnl === 0 ? "open" : `${t.pnl > 0 ? "+" : ""}${t.pnl.toFixed(2)}`}
        </span>
      ),
    },
  ];

  return (
    <div className="flex flex-col gap-4">
      <div>
        <h1 className="font-display text-lg font-bold text-fg">Trade log</h1>
        <p className="text-sm text-fg-muted">Full audit trail across every account and strategy.</p>
      </div>
      <DataTable columns={columns} rows={trades} emptyLabel="No trades recorded yet." />
    </div>
  );
}
