"use client";

import { useQuery } from "@tanstack/react-query";
import { getPaperStatus } from "@/lib/api";
import Badge from "@/components/Badge";
import EmptyState from "@/components/EmptyState";
import { TestTube2, Activity, TrendingUp, BarChart3 } from "lucide-react";
import StatCard from "@/components/StatCard";

export default function PaperPage() {
    const { data, isLoading, isError } = useQuery({
        queryKey: ["paper"],
        queryFn: getPaperStatus,
        refetchInterval: 30_000,
    });

    const status = data?.data;

    return (
        <div className="p-6 max-w-4xl mx-auto space-y-6 animate-fade-in">
            <div>
                <h1 className="text-2xl font-bold text-slate-100 tracking-tight flex items-center gap-2">
                    <TestTube2 className="w-6 h-6 text-brand-400" /> Paper Trading
                </h1>
                <p className="text-sm text-slate-400 mt-1">
                    Simulated trades without real capital · GET /v1/paper/
                </p>
            </div>

            {isLoading ? (
                <div className="grid grid-cols-3 gap-4">
                    {[...Array(3)].map((_, i) => <div key={i} className="card h-24 animate-pulse bg-surface-700/40" />)}
                </div>
            ) : isError ? (
                <EmptyState icon={<TestTube2 className="w-5 h-5" />} title="Backend offline"
                    description="Start the backend: cd backend && uvicorn app.main:app --reload" />
            ) : status ? (
                <>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                        <StatCard label="Engine Status" value={status.status ?? "—"} icon={<Activity className="w-4 h-4" />} />
                        <StatCard label="Mode" value={status.mode ?? "—"} icon={<BarChart3 className="w-4 h-4" />} />
                        <StatCard label="Open Trades" value={status.open_trades ?? 0} icon={<TrendingUp className="w-4 h-4" />} />
                        <StatCard label="Active Positions" value={status.active_positions ?? 0} icon={<TrendingUp className="w-4 h-4" />} />
                    </div>

                    <div className="card">
                        <div className="flex items-center gap-2 mb-3">
                            <h2 className="section-title">Engine</h2>
                            <Badge variant={status.engine === "running" ? "buy" : "neutral"}>
                                {status.engine ?? "not_started"}
                            </Badge>
                        </div>
                        <p className="text-sm text-slate-400">{status.description}</p>
                    </div>

                    <div className="card border border-dashed border-white/10">
                        <h2 className="section-title mb-4">How Paper Trading Works</h2>
                        <ul className="space-y-3">
                            {[
                                "Log trades through the Trades page — they are tracked in the database",
                                "The AI model generates signals which you can act on without real money",
                                "Positions and P&L are calculated from your entry/exit prices",
                                "Run a backtest first to validate your strategy before going live",
                            ].map((item, i) => (
                                <li key={i} className="flex items-start gap-2 text-sm text-slate-400">
                                    <span className="w-5 h-5 rounded-full bg-brand-600/20 text-brand-400 flex items-center justify-center text-xs shrink-0 mt-0.5">{i + 1}</span>
                                    {item}
                                </li>
                            ))}
                        </ul>
                    </div>
                </>
            ) : null}
        </div>
    );
}
