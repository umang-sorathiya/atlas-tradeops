import type { DashboardSummary, Strategy, TradingAccount, TradeLogEntry } from "./types";
import { DEMO_SUMMARY, DEMO_STRATEGIES, DEMO_ACCOUNTS, DEMO_TRADES } from "./demo-data";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

async function safeGet<T>(path: string, fallback: T): Promise<T> {
  try {
    const res = await fetch(`${API_URL}${path}`, { cache: "no-store" });
    if (!res.ok) return fallback;
    return (await res.json()) as T;
  } catch {
    // API not running yet (or unreachable) -- fall back to demo data so the
    // console still renders something meaningful while services/api is stood up.
    return fallback;
  }
}

export async function getDashboardSummary(): Promise<DashboardSummary> {
  return safeGet("/dashboard/summary", DEMO_SUMMARY);
}

export async function listStrategies(): Promise<Strategy[]> {
  return safeGet("/strategies", DEMO_STRATEGIES);
}

export async function listAccounts(): Promise<TradingAccount[]> {
  return safeGet("/accounts", DEMO_ACCOUNTS);
}

export async function listTrades(): Promise<TradeLogEntry[]> {
  return safeGet("/trades", DEMO_TRADES);
}

export async function setKillSwitch(engaged: boolean): Promise<{ engaged: boolean }> {
  try {
    const res = await fetch(`${API_URL}/commands/kill-switch`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ engaged }),
    });
    return await res.json();
  } catch {
    return { engaged };
  }
}

export async function setStrategyLiveToggle(
  strategyId: string,
  accountId: string,
  live: boolean
): Promise<{ ok: boolean }> {
  try {
    const res = await fetch(`${API_URL}/commands/live-toggle`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ strategy_id: strategyId, account_id: accountId, live }),
    });
    return await res.json();
  } catch {
    return { ok: false };
  }
}
