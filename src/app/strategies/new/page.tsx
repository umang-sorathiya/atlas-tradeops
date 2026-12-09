"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";

const RULE_PRESETS = [
  { value: "rsi_reversion", label: "RSI mean reversion" },
  { value: "ema_cross", label: "EMA crossover" },
  { value: "macd_momentum", label: "MACD momentum" },
];

export default function NewStrategyPage() {
  const router = useRouter();
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [form, setForm] = useState({
    name: "",
    asset: "BTC/USDT",
    rulePreset: "rsi_reversion",
    rsiPeriod: 14,
    rsiOversold: 30,
    rsiOverbought: 70,
  });

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
      const res = await fetch(`${apiUrl}/strategies`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name: form.name,
          type: "indicator",
          asset: form.asset,
          config: {
            preset: form.rulePreset,
            rsi_period: form.rsiPeriod,
            rsi_oversold: form.rsiOversold,
            rsi_overbought: form.rsiOverbought,
          },
        }),
      });
      if (!res.ok) throw new Error("API rejected the request");
      router.push("/strategies");
    } catch {
      setError(
        "Couldn't reach services/api — make sure it's running (see README). Nothing was saved yet."
      );
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="max-w-xl">
      <h1 className="font-display text-lg font-bold text-fg">New strategy</h1>
      <p className="mb-6 text-sm text-fg-muted">
        MVP scope covers indicator-based rules. Custom-script and ML strategy types come in a later phase.
      </p>

      <form onSubmit={handleSubmit} className="panel flex flex-col gap-4 p-5">
        <label className="flex flex-col gap-1.5 text-sm">
          <span className="text-fg-muted">Name</span>
          <input
            required
            value={form.name}
            onChange={(e) => setForm({ ...form, name: e.target.value })}
            placeholder="e.g. RSI Mean Reversion — BTC"
            className="rounded-panel border border-line bg-ink px-3 py-2 text-fg outline-none focus:border-signal-amber"
          />
        </label>

        <label className="flex flex-col gap-1.5 text-sm">
          <span className="text-fg-muted">Asset</span>
          <select
            value={form.asset}
            onChange={(e) => setForm({ ...form, asset: e.target.value })}
            className="rounded-panel border border-line bg-ink px-3 py-2 text-fg outline-none focus:border-signal-amber"
          >
            <option value="BTC/USDT">BTC/USDT</option>
            <option value="XAUUSD" disabled>
              XAUUSD (Phase 2 — needs MT5 connector)
            </option>
          </select>
        </label>

        <label className="flex flex-col gap-1.5 text-sm">
          <span className="text-fg-muted">Rule preset</span>
          <select
            value={form.rulePreset}
            onChange={(e) => setForm({ ...form, rulePreset: e.target.value })}
            className="rounded-panel border border-line bg-ink px-3 py-2 text-fg outline-none focus:border-signal-amber"
          >
            {RULE_PRESETS.map((p) => (
              <option key={p.value} value={p.value}>
                {p.label}
              </option>
            ))}
          </select>
        </label>

        {form.rulePreset === "rsi_reversion" && (
          <div className="grid grid-cols-3 gap-3">
            <label className="flex flex-col gap-1.5 text-sm">
              <span className="text-fg-muted">RSI period</span>
              <input
                type="number"
                value={form.rsiPeriod}
                onChange={(e) => setForm({ ...form, rsiPeriod: Number(e.target.value) })}
                className="mono-tabular rounded-panel border border-line bg-ink px-3 py-2 text-fg outline-none focus:border-signal-amber"
              />
            </label>
            <label className="flex flex-col gap-1.5 text-sm">
              <span className="text-fg-muted">Oversold</span>
              <input
                type="number"
                value={form.rsiOversold}
                onChange={(e) => setForm({ ...form, rsiOversold: Number(e.target.value) })}
                className="mono-tabular rounded-panel border border-line bg-ink px-3 py-2 text-fg outline-none focus:border-signal-amber"
              />
            </label>
            <label className="flex flex-col gap-1.5 text-sm">
              <span className="text-fg-muted">Overbought</span>
              <input
                type="number"
                value={form.rsiOverbought}
                onChange={(e) => setForm({ ...form, rsiOverbought: Number(e.target.value) })}
                className="mono-tabular rounded-panel border border-line bg-ink px-3 py-2 text-fg outline-none focus:border-signal-amber"
              />
            </label>
          </div>
        )}

        {error && <p className="text-xs text-signal-red">{error}</p>}

        <div className="flex items-center gap-3 pt-2">
          <button
            type="submit"
            disabled={submitting}
            className="rounded-panel bg-signal-amber px-4 py-2 text-sm font-medium text-ink hover:brightness-110 disabled:opacity-60"
          >
            {submitting ? "Saving…" : "Save as paused"}
          </button>
          <p className="text-xs text-fg-faint">
            New strategies always start paused. Run a backtest before arming any account.
          </p>
        </div>
      </form>
    </div>
  );
}
