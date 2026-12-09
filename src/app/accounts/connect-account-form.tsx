"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { ShieldAlert } from "lucide-react";

export function ConnectAccountForm() {
  const router = useRouter();
  const [broker, setBroker] = useState<"ccxt_binance" | "mt5_metaapi">("ccxt_binance");
  const [label, setLabel] = useState("");
  const [apiKey, setApiKey] = useState("");
  const [apiSecret, setApiSecret] = useState("");
  const [metaApiToken, setMetaApiToken] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
      const res = await fetch(`${apiUrl}/accounts`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          label,
          broker,
          credentials:
            broker === "ccxt_binance"
              ? { api_key: apiKey, api_secret: apiSecret }
              : { meta_api_token: metaApiToken },
        }),
      });
      if (!res.ok) throw new Error("rejected");
      setLabel("");
      setApiKey("");
      setApiSecret("");
      setMetaApiToken("");
      router.refresh();
    } catch {
      setError("Couldn't reach services/api — make sure it's running (see README).");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="panel flex max-w-xl flex-col gap-4 p-5">
      <h2 className="text-sm font-medium text-fg">Connect an account</h2>

      <label className="flex flex-col gap-1.5 text-sm">
        <span className="text-fg-muted">Label</span>
        <input
          required
          value={label}
          onChange={(e) => setLabel(e.target.value)}
          placeholder="e.g. Binance · Main"
          className="rounded-panel border border-line bg-ink px-3 py-2 text-fg outline-none focus:border-signal-amber"
        />
      </label>

      <label className="flex flex-col gap-1.5 text-sm">
        <span className="text-fg-muted">Broker</span>
        <select
          value={broker}
          onChange={(e) => setBroker(e.target.value as typeof broker)}
          className="rounded-panel border border-line bg-ink px-3 py-2 text-fg outline-none focus:border-signal-amber"
        >
          <option value="ccxt_binance">Binance — BTC/crypto (ccxt)</option>
          <option value="mt5_metaapi">MT5 — Gold/XAUUSD (MetaApi)</option>
        </select>
      </label>

      {broker === "ccxt_binance" ? (
        <div className="grid grid-cols-2 gap-3">
          <label className="flex flex-col gap-1.5 text-sm">
            <span className="text-fg-muted">API key</span>
            <input
              required
              value={apiKey}
              onChange={(e) => setApiKey(e.target.value)}
              className="mono-tabular rounded-panel border border-line bg-ink px-3 py-2 text-fg outline-none focus:border-signal-amber"
            />
          </label>
          <label className="flex flex-col gap-1.5 text-sm">
            <span className="text-fg-muted">API secret</span>
            <input
              required
              type="password"
              value={apiSecret}
              onChange={(e) => setApiSecret(e.target.value)}
              className="mono-tabular rounded-panel border border-line bg-ink px-3 py-2 text-fg outline-none focus:border-signal-amber"
            />
          </label>
        </div>
      ) : (
        <label className="flex flex-col gap-1.5 text-sm">
          <span className="text-fg-muted">MetaApi token</span>
          <input
            required
            type="password"
            value={metaApiToken}
            onChange={(e) => setMetaApiToken(e.target.value)}
            className="mono-tabular rounded-panel border border-line bg-ink px-3 py-2 text-fg outline-none focus:border-signal-amber"
          />
        </label>
      )}

      <div className="flex items-start gap-2 rounded-panel border border-signal-amber/30 bg-signal-amber/5 px-3 py-2 text-xs text-fg-muted">
        <ShieldAlert size={14} className="mt-0.5 shrink-0 text-signal-amber" />
        <p>
          Use a trade-only key with withdrawals disabled. Keys are encrypted at rest by services/api and
          never rendered again after saving.
        </p>
      </div>

      {error && <p className="text-xs text-signal-red">{error}</p>}

      <div>
        <button
          type="submit"
          disabled={submitting}
          className="rounded-panel bg-signal-amber px-4 py-2 text-sm font-medium text-ink hover:brightness-110 disabled:opacity-60"
        >
          {submitting ? "Connecting…" : "Connect account"}
        </button>
      </div>
    </form>
  );
}
