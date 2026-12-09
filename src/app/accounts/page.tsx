import { listAccounts } from "@/lib/api";
import { DataTable, type Column } from "@/components/data-table";
import type { TradingAccount } from "@/lib/types";
import { ConnectAccountForm } from "./connect-account-form";

const BROKER_LABEL: Record<TradingAccount["broker"], string> = {
  ccxt_binance: "Binance (ccxt)",
  mt5_metaapi: "MT5 (MetaApi)",
};

const STATUS_CLASS: Record<TradingAccount["status"], string> = {
  connected: "bg-signal-green/10 text-signal-green",
  disconnected: "bg-fg-faint/10 text-fg-muted",
  error: "bg-signal-red/10 text-signal-red",
};

export default async function AccountsPage() {
  const accounts = await listAccounts();

  const columns: Column<TradingAccount>[] = [
    { header: "Label", render: (a) => <span className="text-fg">{a.label}</span> },
    { header: "Broker", render: (a) => <span className="text-fg-muted">{BROKER_LABEL[a.broker]}</span> },
    { header: "Asset", render: (a) => <span className="mono-tabular text-fg-muted">{a.asset}</span> },
    {
      header: "Status",
      render: (a) => (
        <span className={`rounded-full px-2 py-0.5 text-[11px] font-medium ${STATUS_CLASS[a.status]}`}>
          {a.status}
        </span>
      ),
    },
    {
      header: "Equity",
      align: "right",
      render: (a) =>
        a.status === "connected" ? (
          <span className="mono-tabular text-fg">${a.equity.toLocaleString(undefined, { maximumFractionDigits: 2 })}</span>
        ) : (
          <span className="text-fg-faint">—</span>
        ),
    },
    {
      header: "Live trading",
      align: "right",
      render: (a) => (
        <span className={a.liveTradingEnabled ? "text-signal-green" : "text-fg-muted"}>
          {a.liveTradingEnabled ? "Armed" : "Paper only"}
        </span>
      ),
    },
  ];

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="font-display text-lg font-bold text-fg">Accounts</h1>
        <p className="text-sm text-fg-muted">
          Connect once here — strategies run across every account below without separate logins.
        </p>
      </div>

      <DataTable columns={columns} rows={accounts} emptyLabel="No accounts connected yet." />

      <ConnectAccountForm />
    </div>
  );
}
