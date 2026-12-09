"use client";

import { useState, useTransition } from "react";
import { useRouter } from "next/navigation";
import { FlaskConical } from "lucide-react";
import { runBacktest } from "@/lib/api";

interface RunBacktestButtonProps {
  strategyId: string;
}

export function RunBacktestButton({ strategyId }: RunBacktestButtonProps) {
  const router = useRouter();
  const [isPending, startTransition] = useTransition();
  const [message, setMessage] = useState<string | null>(null);
  const [ok, setOk] = useState<boolean | null>(null);

  function handleRun() {
    startTransition(async () => {
      setMessage(null);
      const result = await runBacktest(strategyId);
      setOk(result.ok);
      setMessage(result.message);
      if (result.ok) {
        router.refresh();
      }
    });
  }

  return (
    <div className="flex flex-col items-end gap-1">
      <button
        type="button"
        onClick={handleRun}
        disabled={isPending}
        className="inline-flex items-center gap-1.5 rounded-panel border border-line px-2.5 py-1.5 text-xs font-medium text-fg-muted transition-colors hover:border-signal-amber hover:text-signal-amber disabled:opacity-60"
        title="Run a bar-by-bar backtest through services/api"
      >
        <FlaskConical size={13} />
        {isPending ? "Running" : "Backtest"}
      </button>
      {message && (
        <span className={`max-w-44 text-right text-[11px] ${ok ? "text-signal-green" : "text-signal-red"}`}>
          {message}
        </span>
      )}
    </div>
  );
}
