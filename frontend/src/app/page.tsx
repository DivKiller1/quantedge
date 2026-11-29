"use client";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { getHealth, getMarketSnapshot, getTopBuys, getTopSells } from "@/lib/api";
import StatCard from "@/components/StatCard";
import Badge from "@/components/Badge";
import EmptyState from "@/components/EmptyState";
import {
  Activity, TrendingUp, TrendingDown, BarChart3, ArrowLeftRight,
  FlaskConical, CalendarDays, BookOpen, Zap, Wifi, WifiOff
} from "lucide-react";
import clsx from "clsx";

export default function DashboardPage() {
  const health = useQuery({ queryKey: ["health"], queryFn: getHealth, refetchInterval: 30_000 });
  const market = useQuery({ queryKey: ["market"], queryFn: getMarketSnapshot, refetchInterval: 60_000 });
  const buys = useQuery({ queryKey: ["top-buys", "10d"], queryFn: () => getTopBuys("10d", 5) });
  const sells = useQuery({ queryKey: ["top-sells", "10d"], queryFn: () => getTopSells("10d", 5) });

  const snap = market.data?.data as any;
  const isOnline = health.data?.status === "ok";
  const nifty = snap?.nifty50;
  const niftyChange = snap?.nifty50_change_pct;
  const vix = snap?.vix;
  const niftyBank = snap?.nifty_bank;

  const topBuys = buys.data?.data ?? [];
  const topSells = sells.data?.data ?? [];

  return (
    <div className="p-6 max-w-6xl mx-auto space-y-6 animate-fade-in">
      <div>
        <h1 className="text-2xl font-bold text-slate-100 tracking-tight">Dashboard</h1>
        <p className="text-sm text-slate-400 mt-1">Real-time market intelligence & AI signals</p>
      </div>

      {/* Stat cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <StatCard
          label="API Status"
          value={health.isLoading ? "Checking…" : isOnline ? "Online" : "Offline"}
          icon={isOnline ? <Wifi className="w-4 h-4" /> : <WifiOff className="w-4 h-4" />}
          sub={health.data?.version ?? ""}
        />
        <StatCard
          label="NIFTY 50"
          value={nifty ? nifty.toLocaleString("en-IN", { maximumFractionDigits: 2 }) : "—"}
          delta={niftyChange}
          icon={<Activity className="w-4 h-4" />}
        />
        <StatCard
          label="NIFTY BANK"
          value={niftyBank ? niftyBank.toLocaleString("en-IN", { maximumFractionDigits: 2 }) : "—"}
          icon={<BarChart3 className="w-4 h-4" />}
        />
        <StatCard
          label="India VIX"
          value={vix ? vix.toFixed(2) : "—"}
          icon={<Zap className="w-4 h-4" />}
        />
      </div>

      {/* Top Buys & Sells */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        {/* Top Buys */}
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h2 className="section-title flex items-center gap-2">
              <TrendingUp className="w-4 h-4 text-buy" /> Top Buys
            </h2>
            <Badge variant="buy">10d</Badge>
          </div>
          {buys.isLoading ? (
            <div className="space-y-2">{[...Array(3)].map((_, i) => <div key={i} className="h-8 bg-surface-700 rounded animate-pulse" />)}</div>
          ) : topBuys.length === 0 ? (
            <EmptyState icon={<TrendingUp className="w-4 h-4" />} title="No signals yet"
              description="Signals will appear once the model runs." />
          ) : (
            <table className="w-full">
              <thead><tr>
                <th className="th">Symbol</th>
                <th className="th text-right">Confidence</th>
                <th className="th text-right">Signal</th>
              </tr></thead>
              <tbody>
                {topBuys.map((s: any) => (
                  <tr key={s.id} className="border-t border-white/5">
                    <td className="td font-mono font-bold text-slate-100">{s.symbol}</td>
                    <td className="td text-right">
                      <div className="flex items-center justify-end gap-2">
                        <div className="w-16 h-1.5 bg-surface-600 rounded-full overflow-hidden">
                          <div className="h-full bg-buy rounded-full" style={{ width: `${(s.confidence ?? 0) * 100}%` }} />
                        </div>
                        <span className="text-xs text-slate-400 font-mono">{((s.confidence ?? 0) * 100).toFixed(0)}%</span>
                      </div>
                    </td>
                    <td className="td text-right font-mono text-xs text-buy">+{Number(s.signal ?? 0).toFixed(3)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>

        {/* Top Sells */}
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h2 className="section-title flex items-center gap-2">
              <TrendingDown className="w-4 h-4 text-sell" /> Top Sells
            </h2>
            <Badge variant="sell">10d</Badge>
          </div>
          {sells.isLoading ? (
            <div className="space-y-2">{[...Array(3)].map((_, i) => <div key={i} className="h-8 bg-surface-700 rounded animate-pulse" />)}</div>
          ) : topSells.length === 0 ? (
            <EmptyState icon={<TrendingDown className="w-4 h-4" />} title="No signals yet"
              description="Signals will appear once the model runs." />
          ) : (
            <table className="w-full">
              <thead><tr>
                <th className="th">Symbol</th>
                <th className="th text-right">Confidence</th>
                <th className="th text-right">Signal</th>
              </tr></thead>
              <tbody>
                {topSells.map((s: any) => (
                  <tr key={s.id} className="border-t border-white/5">
                    <td className="td font-mono font-bold text-slate-100">{s.symbol}</td>
                    <td className="td text-right">
                      <div className="flex items-center justify-end gap-2">
                        <div className="w-16 h-1.5 bg-surface-600 rounded-full overflow-hidden">
                          <div className="h-full bg-sell rounded-full" style={{ width: `${(s.confidence ?? 0) * 100}%` }} />
                        </div>
                        <span className="text-xs text-slate-400 font-mono">{((s.confidence ?? 0) * 100).toFixed(0)}%</span>
                      </div>
                    </td>
                    <td className="td text-right font-mono text-xs text-sell">{Number(s.signal ?? 0).toFixed(3)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>

      {/* Quick Nav */}
      <div>
        <h2 className="section-title mb-4">Quick Access</h2>
        <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
          {[
            { href: "/signals", icon: <TrendingUp className="w-4 h-4" />, label: "Signals", desc: "Ranked AI signals" },
            { href: "/trades", icon: <ArrowLeftRight className="w-4 h-4" />, label: "Trades", desc: "Log & track trades" },
            { href: "/backtest", icon: <FlaskConical className="w-4 h-4" />, label: "Backtest", desc: "Run strategies" },
            { href: "/market", icon: <BarChart3 className="w-4 h-4" />, label: "Market", desc: "Live indices & VIX" },
            { href: "/calendar", icon: <CalendarDays className="w-4 h-4" />, label: "Calendar", desc: "Earnings & dividends" },
            { href: "/learn", icon: <BookOpen className="w-4 h-4" />, label: "Learn", desc: "Lessons & post-mortems" },
          ].map(({ href, icon, label, desc }) => (
            <Link key={href} href={href}
              className="card border border-white/5 hover:border-brand-500/30 flex items-center gap-3 transition-colors group">
              <div className="w-8 h-8 rounded-lg bg-brand-600/15 text-brand-400 flex items-center justify-center shrink-0">
                {icon}
              </div>
              <div>
                <p className="text-sm font-semibold text-slate-200 group-hover:text-white transition-colors">{label}</p>
                <p className="text-xs text-slate-500">{desc}</p>
              </div>
            </Link>
          ))}
        </div>
      </div>
    </div>
  );
}
