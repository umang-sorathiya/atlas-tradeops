"use client";

import { useState, useTransition } from "react";
import { OctagonX, ShieldCheck } from "lucide-react";
import { setKillSwitch } from "@/lib/api";

interface TopBarProps {
  killSwitchEngaged: boolean;
  totalEquity: number;
  totalDailyPnlPct: number;
}

export function TopBar({ killSwitchEngaged, totalEquity, totalDailyPnlPct }: TopBarProps) {
  const [engaged, setEngaged] = useState(killSwitchEngaged);
  const [isPending, startTransition] = useTransition();
  const pnlPositive = totalDailyPnlPct >= 0;

  function handleToggle() {
    const next = !engaged;
    startTransition(async () => {
      setEngaged(next);
      await setKillSwitch(next);
    });
  }

  return (
    <header className="flex h-14 shrink-0 items-center justify-between border-b border-line bg-surface px-6">
      <div className="flex items-center gap-6">
        <div>
          <p className="text-[11px] uppercase tracking-wide text-fg-muted">Total equity</p>
          <p className="mono-tabular text-sm font-medium text-fg">
            ${totalEquity.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
          </p>
        </div>
        <div>
          <p className="text-[11px] uppercase tracking-wide text-fg-muted">24h</p>
          <p
            className={`mono-tabular text-sm font-medium ${
              pnlPositive ? "text-signal-green" : "text-signal-red"
            }`}
          >
            {pnlPositive ? "+" : ""}
            {totalDailyPnlPct.toFixed(2)}%
          </p>
        </div>
      </div>

      <button
        onClick={handleToggle}
        disabled={isPending}
        className={`flex items-center gap-2 rounded-panel border px-3 py-1.5 text-xs font-medium transition-colors disabled:opacity-60 ${
          engaged
            ? "border-signal-red/40 bg-signal-red/10 text-signal-red hover:bg-signal-red/20"
            : "border-line text-fg-muted hover:border-signal-red/40 hover:text-signal-red"
        }`}
        title="Immediately halts live trading across every connected account"
      >
        {engaged ? <OctagonX size={14} /> : <ShieldCheck size={14} />}
        {engaged ? "Kill switch engaged" : "Kill switch armed off"}
      </button>
    </header>
  );
}
