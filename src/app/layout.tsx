import type { Metadata } from "next";
import { Space_Grotesk, IBM_Plex_Sans, IBM_Plex_Mono } from "next/font/google";
import "./globals.css";
import { NavRail } from "@/components/nav-rail";
import { TopBar } from "@/components/top-bar";
import { getDashboardSummary } from "@/lib/api";

const display = Space_Grotesk({
  subsets: ["latin"],
  weight: ["500", "700"],
  variable: "--font-display-loaded",
});

const body = IBM_Plex_Sans({
  subsets: ["latin"],
  weight: ["400", "500", "600"],
  variable: "--font-body-loaded",
});

const mono = IBM_Plex_Mono({
  subsets: ["latin"],
  weight: ["400", "500"],
  variable: "--font-mono-loaded",
});

export const metadata: Metadata = {
  title: "Atlas TradeOps",
  description: "Multi-account automated trading strategy console",
};

export default async function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  const summary = await getDashboardSummary();

  return (
    <html lang="en" className={`${display.variable} ${body.variable} ${mono.variable}`}>
      <body>
        <div className="flex h-screen overflow-hidden">
          <NavRail />
          <div className="flex flex-1 flex-col overflow-hidden">
            <TopBar
              killSwitchEngaged={summary.killSwitchEngaged}
              totalEquity={summary.totalEquity}
              totalDailyPnlPct={summary.totalDailyPnlPct}
            />
            <main className="console-grid-bg flex-1 overflow-y-auto p-6">
              {children}
            </main>
          </div>
        </div>
      </body>
    </html>
  );
}
