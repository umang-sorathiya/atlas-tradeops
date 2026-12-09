"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { LayoutGrid, SlidersHorizontal, Wallet, ListOrdered } from "lucide-react";

const LINKS = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutGrid },
  { href: "/strategies", label: "Strategies", icon: SlidersHorizontal },
  { href: "/accounts", label: "Accounts", icon: Wallet },
  { href: "/trades", label: "Trade log", icon: ListOrdered },
];

export function NavRail() {
  const pathname = usePathname();

  return (
    <nav className="flex w-56 shrink-0 flex-col border-r border-line bg-surface">
      <div className="flex h-14 items-center gap-2 border-b border-line px-5">
        <span className="h-2 w-2 rounded-full bg-signal-amber" />
        <span className="font-display text-sm font-bold tracking-[0.14em] text-fg">
          ATLAS
        </span>
      </div>
      <div className="flex flex-1 flex-col gap-1 p-3">
        {LINKS.map(({ href, label, icon: Icon }) => {
          const active = pathname?.startsWith(href);
          return (
            <Link
              key={href}
              href={href}
              className={`flex items-center gap-3 rounded-panel px-3 py-2 text-sm transition-colors ${
                active
                  ? "bg-surface-raised text-fg"
                  : "text-fg-muted hover:bg-surface-raised hover:text-fg"
              }`}
            >
              <Icon size={16} strokeWidth={1.75} />
              {label}
            </Link>
          );
        })}
      </div>
      <div className="border-t border-line p-4 text-[11px] leading-relaxed text-fg-faint">
        <p className="font-mono">Phase 1 · MVP</p>
        <p>Single-user, indicator strategies, BTC/USDT.</p>
      </div>
    </nav>
  );
}
