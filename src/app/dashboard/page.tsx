import Link from "next/link";
import { getDashboardSummary, listStrategies, listTrades } from "@/lib/api";
import { PulseStrip } from "@/components/pulse-strip";
import { StatCard } from "@/components/stat-card";

export default async function DashboardPage() {
  const [summary, strategies, trades] = await Promise.all([
    getDashboardSummary(),
    listStrategies(),
    listTrades(),
  ]);

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="font-display text-lg font-bold text-fg">
          Operations overview
        </h1>
        <p className="text-sm text-fg-muted">
          Every connected account, in one view — no per-account logins.
        </p>
      </div>

      <PulseStrip accounts={summary.accounts} />

      <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
        <StatCard label="Connected accounts" value={String(summary.connectedAccounts)} />
        <StatCard
          label="Live strategies"
          value={String(summary.liveStrategies)}
          tone={summary.liveStrategies > 0 ? "positive" : "neutral"}
        />
        <StatCard
          label="Kill switch"
          value={summary.killSwitchEngaged ? "Engaged" : "Off"}
          tone={summary.killSwitchEngaged ? "negative" : "neutral"}
        />
        <StatCard
          label="24h P&L"
          value={`${summary.totalDailyPnlPct >= 0 ? "+" : ""}${summary.totalDailyPnlPct.toFixed(2)}%`}
          tone={summary.totalDailyPnlPct >= 0 ? "positive" : "negative"}
        />
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <div className="panel">
          <div className="flex items-center justify-between border-b border-line px-4 py-3">
            <h2 className="text-sm font-medium text-fg">Strategies</h2>
            <Link href="/strategies" className="text-xs text-signal-amber hover:underline">
              View all
            </Link>
          </div>
          <ul className="divide-y divide-line">
            {strategies.map((s) => (
              <li key={s.id} className="flex items-center justify-between px-4 py-3">
                <div>
                  <p className="text-sm text-fg">{s.name}</p>
                  <p className="text-xs text-fg-muted">
                    {s.asset} · {s.type.replace("_", " ")}
                  </p>
                </div>
                <span
                  className={`rounded-full px-2 py-0.5 text-[11px] font-medium ${
                    s.status === "live"
                      ? "bg-signal-green/10 text-signal-green"
                      : s.status === "paper"
                      ? "bg-signal-blue/10 text-signal-blue"
                      : "bg-fg-faint/10 text-fg-muted"
                  }`}
                >
                  {s.status}
                </span>
              </li>
            ))}
          </ul>
        </div>

        <div className="panel">
          <div className="flex items-center justify-between border-b border-line px-4 py-3">
            <h2 className="text-sm font-medium text-fg">Recent trades</h2>
            <Link href="/trades" className="text-xs text-signal-amber hover:underline">
              View all
            </Link>
          </div>
          <ul className="divide-y divide-line">
            {trades.map((t) => (
              <li key={t.id} className="flex items-center justify-between px-4 py-3">
                <div>
                  <p className="text-sm text-fg">
                    {t.side === "buy" ? "Buy" : "Sell"} {t.asset}
                  </p>
                  <p className="text-xs text-fg-muted">
                    {t.accountLabel} · {t.strategyName}
                  </p>
                </div>
                <span
                  className={`mono-tabular text-sm ${
                    t.pnl > 0 ? "text-signal-green" : t.pnl < 0 ? "text-signal-red" : "text-fg-muted"
                  }`}
                >
                  {t.pnl === 0 ? "open" : `${t.pnl > 0 ? "+" : ""}${t.pnl.toFixed(2)}`}
                </span>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}
