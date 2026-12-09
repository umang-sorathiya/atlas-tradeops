import Link from "next/link";
import { Plus } from "lucide-react";
import { listStrategies } from "@/lib/api";
import { DataTable, type Column } from "@/components/data-table";
import type { Strategy } from "@/lib/types";

const STATUS_CLASS: Record<Strategy["status"], string> = {
  live: "bg-signal-green/10 text-signal-green",
  paper: "bg-signal-blue/10 text-signal-blue",
  paused: "bg-fg-faint/10 text-fg-muted",
};

export default async function StrategiesPage() {
  const strategies = await listStrategies();

  const columns: Column<Strategy>[] = [
    { header: "Name", render: (s) => <span className="text-fg">{s.name}</span> },
    { header: "Type", render: (s) => <span className="text-fg-muted">{s.type.replace("_", " ")}</span> },
    { header: "Asset", render: (s) => <span className="mono-tabular text-fg-muted">{s.asset}</span> },
    {
      header: "Status",
      render: (s) => (
        <span className={`rounded-full px-2 py-0.5 text-[11px] font-medium ${STATUS_CLASS[s.status]}`}>
          {s.status}
        </span>
      ),
    },
    {
      header: "Backtest return",
      align: "right",
      render: (s) =>
        s.lastBacktestReturnPct == null ? (
          <span className="text-fg-faint">not run</span>
        ) : (
          <span
            className={`mono-tabular ${s.lastBacktestReturnPct >= 0 ? "text-signal-green" : "text-signal-red"}`}
          >
            {s.lastBacktestReturnPct >= 0 ? "+" : ""}
            {s.lastBacktestReturnPct.toFixed(1)}%
          </span>
        ),
    },
    {
      header: "Max drawdown",
      align: "right",
      render: (s) =>
        s.lastBacktestMaxDrawdownPct == null ? (
          <span className="text-fg-faint">—</span>
        ) : (
          <span className="mono-tabular text-signal-red">{s.lastBacktestMaxDrawdownPct.toFixed(1)}%</span>
        ),
    },
  ];

  return (
    <div className="flex flex-col gap-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-display text-lg font-bold text-fg">Strategies</h1>
          <p className="text-sm text-fg-muted">
            Every strategy backtests before it can be armed live on any account.
          </p>
        </div>
        <Link
          href="/strategies/new"
          className="flex items-center gap-1.5 rounded-panel bg-signal-amber px-3 py-1.5 text-xs font-medium text-ink hover:brightness-110"
        >
          <Plus size={14} />
          New strategy
        </Link>
      </div>

      <DataTable columns={columns} rows={strategies} emptyLabel="No strategies yet — create your first one." />
    </div>
  );
}
