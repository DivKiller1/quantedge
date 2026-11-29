"use client";

import { useQuery } from "@tanstack/react-query";
import { getMarketSnapshot } from "@/lib/api";
import EmptyState from "@/components/EmptyState";
import { BarChart3, RefreshCw, TrendingUp, TrendingDown, Activity, Zap } from "lucide-react";
import Badge from "@/components/Badge";
import clsx from "clsx";

interface IndexCardProps {
    label: string;
    value?: number;
    change?: number;
    icon: React.ReactNode;
}

function IndexCard({ label, value, change, icon }: IndexCardProps) {
    const formatted = value ? value.toLocaleString("en-IN", { maximumFractionDigits: 2 }) : "—";
    const isPos = (change ?? 0) >= 0;
    return (
        <div className="card flex flex-col gap-2">
            <div className="flex items-center justify-between">
                <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">{label}</span>
                <div className="w-7 h-7 rounded-lg bg-brand-600/15 flex items-center justify-center text-brand-400">{icon}</div>
            </div>
            <p className="text-2xl font-bold text-slate-100 tracking-tight">{formatted}</p>
            {change !== undefined && (
                <div className={clsx("flex items-center gap-1 text-xs font-semibold", isPos ? "text-buy" : "text-sell")}>
                    {isPos ? <TrendingUp className="w-3 h-3" /> : <TrendingDown className="w-3 h-3" />}
                    {isPos ? "+" : ""}{change?.toFixed(2)}%
                </div>
            )}
        </div>
    );
}

export default function MarketPage() {
    const { data, isLoading, isError, refetch, isFetching } = useQuery({
        queryKey: ["market"],
        queryFn: getMarketSnapshot,
        refetchInterval: 60_000,
    });

    const snap = data?.data as any;

    return (
        <div className="p-6 max-w-5xl mx-auto space-y-6 animate-fade-in">
            <div className="flex items-start justify-between">
                <div>
                    <h1 className="text-2xl font-bold text-slate-100 tracking-tight flex items-center gap-2">
                        <BarChart3 className="w-6 h-6 text-brand-400" /> Market Snapshot
                        {snap?.market_status && (
                            <Badge variant={snap.market_status === "Live" ? "buy" : "stub"}>
                                {snap.market_status}
                            </Badge>
                        )}
                    </h1>
                    <p className="text-sm text-slate-400 mt-1">
                        Live Indian market data · auto-refreshes every 60s
                        {snap?.extra?.source && (
                            <span className="ml-2 text-slate-500">· source: {String(snap.extra.source)}</span>
                        )}
                    </p>
                </div>
                <button onClick={() => refetch()} disabled={isFetching} className="btn-secondary text-xs">
                    <RefreshCw className={`w-3.5 h-3.5 ${isFetching ? "animate-spin" : ""}`} />
                    Refresh
                </button>
            </div>

            {/* Index cards */}
            {isLoading ? (
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                    {[...Array(4)].map((_, i) => (
                        <div key={i} className="card h-28 animate-pulse bg-surface-700/40" />
                    ))}
                </div>
            ) : isError ? (
                <EmptyState
                    icon={<BarChart3 className="w-5 h-5" />}
                    title="Could not reach /v1/market/"
                    description="Make sure the backend is running: cd backend && uvicorn app.main:app --reload"
                />
            ) : (
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                    <IndexCard label="NIFTY 50" value={snap?.nifty50} change={snap?.nifty50_change_pct} icon={<Activity className="w-4 h-4" />} />
                    <IndexCard label="NIFTY BANK" value={snap?.nifty_bank} change={snap?.nifty_bank_change_pct} icon={<BarChart3 className="w-4 h-4" />} />
                    <IndexCard label="SENSEX" value={snap?.sensex} icon={<TrendingUp className="w-4 h-4" />} />
                    <IndexCard label="INDIA VIX" value={snap?.vix} icon={<Zap className="w-4 h-4" />} />
                </div>
            )}

            {/* FII/DII */}
            <div className="card">
                <div className="flex items-center justify-between mb-4">
                    <h2 className="section-title">FII / DII Flow</h2>
                    <Badge variant="stub">Coming Soon</Badge>
                </div>
                {snap?.fii_dii_json ? (
                    <pre className="text-xs text-slate-400 bg-surface-700 rounded-lg p-4 overflow-auto">
                        {JSON.stringify(snap.fii_dii_json, null, 2)}
                    </pre>
                ) : (
                    <EmptyState
                        icon={<TrendingUp className="w-5 h-5" />}
                        title="FII/DII data not yet available"
                        description="Populated by the scheduler job (job_fetch_fii_dii) running at 5 PM on trading days."
                    />
                )}
            </div>

            {/* Breadth */}
            <div className="card">
                <div className="flex items-center justify-between mb-4">
                    <h2 className="section-title">Market Breadth</h2>
                    {snap?.nifty_breadth ? (
                        <Badge variant={snap.nifty_breadth > 0.5 ? "buy" : "sell"}>
                            Breadth: {(snap.nifty_breadth * 100).toFixed(0)}%
                        </Badge>
                    ) : (
                        <Badge variant="stub">Coming Soon</Badge>
                    )}
                </div>
                <div className="grid grid-cols-3 md:grid-cols-6 gap-2">
                    {["IT", "Banking", "Auto", "Pharma", "FMCG", "Energy", "Metals", "Realty", "Media", "Tele", "Infra", "PSU"].map((s) => {
                        const val = snap?.sector_breadth?.[s] ?? 0;
                        const isPos = val >= 0.5;
                        return (
                            <div key={s} className="bg-surface-700/40 rounded-lg p-3 text-center">
                                <p className="text-[11px] font-semibold text-slate-400">{s}</p>
                                <div className="mt-1.5 flex items-center gap-2">
                                    <div className="flex-1 h-1.5 bg-surface-600 rounded-full overflow-hidden">
                                        <div 
                                            className={clsx("h-full transition-all duration-500", isPos ? "bg-buy" : "bg-sell")}
                                            style={{ width: `${val * 100}%` }}
                                        />
                                    </div>
                                    <span className={clsx("text-[10px] font-bold", isPos ? "text-buy" : "text-sell")}>
                                        {(val * 100).toFixed(0)}%
                                    </span>
                                </div>
                            </div>
                        );
                    })}
                </div>
            </div>
        </div>
    );
}
