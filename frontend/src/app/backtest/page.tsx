"use client";

import { useState } from "react";
import { useQuery, useMutation } from "@tanstack/react-query";
import { runBacktest, listBacktestRuns, RunBacktestPayload } from "@/lib/api";
import Badge from "@/components/Badge";
import EmptyState from "@/components/EmptyState";
import { FlaskConical, Play, AlertCircle, ChevronLeft, ChevronRight } from "lucide-react";
import clsx from "clsx";

export default function BacktestPage() {
    const [page, setPage] = useState(1);
    const [form, setForm] = useState<RunBacktestPayload & { symbolsRaw: string }>({
        strategy: "buy_hold", start_date: "2023-01-01", end_date: "2024-01-01", symbolsRaw: "RELIANCE",
    });
    const [submitMsg, setSubmitMsg] = useState<string | null>(null);

    const runs = useQuery({
        queryKey: ["backtest-runs", page],
        queryFn: () => listBacktestRuns(page, 20),
    });

    const mutation = useMutation({
        mutationFn: (payload: RunBacktestPayload) => runBacktest(payload),
        onSuccess: (res) => {
            if (res.errors?.length) setSubmitMsg(`⚠️ ${res.errors[0].message}`);
            else setSubmitMsg("✅ Backtest queued");
        },
        onError: () => setSubmitMsg("❌ Network error"),
    });

    const handleRun = (e: React.FormEvent) => {
        e.preventDefault();
        setSubmitMsg(null);
        const symbols = form.symbolsRaw ? form.symbolsRaw.split(",").map((s) => s.trim().toUpperCase()) : undefined;
        mutation.mutate({ strategy: form.strategy, start_date: form.start_date, end_date: form.end_date, symbols });
    };

    const runList = runs.data?.data ?? [];

    return (
        <div className="p-6 max-w-5xl mx-auto space-y-6 animate-fade-in">
            <div>
                <h1 className="text-2xl font-bold text-slate-100 tracking-tight flex items-center gap-2">
                    <FlaskConical className="w-6 h-6 text-brand-400" />
                    Backtest
                </h1>
                <p className="text-sm text-slate-400 mt-1">Run strategy simulations via POST /v1/backtest/run</p>
            </div>

            <div className="stub-banner">
                <AlertCircle className="w-4 h-4 shrink-0" />
                <span><strong className="text-amber-300">Milestone 1 engine</strong> — deterministic historical backtesting is active for one stored symbol using <code>buy_hold</code> or <code>sma_cross</code>. Advanced multi-asset simulation arrives in the Rust engine milestones.</span>
            </div>

            {/* Run form */}
            <div className="card border border-brand-500/10">
                <h2 className="section-title mb-4">Configure Run</h2>
                <form onSubmit={handleRun} className="grid grid-cols-2 md:grid-cols-4 gap-4">
                    <div className="col-span-2">
                        <label className="label">Strategy Name *</label>
                        <select className="input" required value={form.strategy} onChange={(e) => setForm({ ...form, strategy: e.target.value })}>
                            <option value="buy_hold">Buy & Hold</option>
                            <option value="sma_cross">SMA Crossover</option>
                        </select>
                    </div>
                    <div>
                        <label className="label">Start Date *</label>
                        <input className="input" type="date" required value={form.start_date} onChange={(e) => setForm({ ...form, start_date: e.target.value })} />
                    </div>
                    <div>
                        <label className="label">End Date *</label>
                        <input className="input" type="date" required value={form.end_date} onChange={(e) => setForm({ ...form, end_date: e.target.value })} />
                    </div>
                    <div className="col-span-2 md:col-span-4">
                        <label className="label">Symbol *</label>
                        <input className="input" required value={form.symbolsRaw} onChange={(e) => setForm({ ...form, symbolsRaw: e.target.value })} placeholder="RELIANCE" />
                        <p className="text-xs text-slate-500 mt-1">Milestone 1 accepts exactly one symbol that already has rows in <code>price_bars</code>.</p>
                    </div>

                    {submitMsg && (
                        <div className={clsx("col-span-2 md:col-span-4 text-sm px-3 py-2 rounded-lg", submitMsg.startsWith("✅") ? "bg-buy/10 text-buy" : "bg-sell/10 text-sell")}>
                            {submitMsg}
                        </div>
                    )}

                    <div className="col-span-2 md:col-span-4 flex justify-end">
                        <button type="submit" className="btn-primary" disabled={mutation.isPending}>
                            <Play className="w-4 h-4" />
                            {mutation.isPending ? "Starting…" : "Run Backtest"}
                        </button>
                    </div>
                </form>
            </div>

            {/* Runs history */}
            <div className="card overflow-hidden">
                <h2 className="section-title mb-4">Run History</h2>
                <div className="overflow-x-auto">
                    <table className="w-full">
                        <thead className="border-b border-white/5">
                            <tr>
                                <th className="th">ID</th>
                                <th className="th">Strategy</th>
                                <th className="th">Status</th>
                                <th className="th text-right">P&L %</th>
                                <th className="th">Created</th>
                            </tr>
                        </thead>
                        <tbody>
                            {runs.isLoading ? (
                                [...Array(5)].map((_, i) => (
                                    <tr key={i}>{[...Array(5)].map((__, j) => <td key={j} className="td"><div className="h-4 bg-surface-700 rounded animate-pulse" /></td>)}</tr>
                                ))
                            ) : runList.length === 0 ? (
                                <tr><td colSpan={5}><EmptyState icon={<FlaskConical className="w-5 h-5" />} title="No backtest runs yet" description="Configure and run your first backtest above." /></td></tr>
                            ) : runList.map((r: any) => (
                                <tr key={r.id} className="border-t border-white/5 table-row-hover">
                                    <td className="td font-mono text-slate-400">#{r.id}</td>
                                    <td className="td font-semibold">{String(r.config?.strategy ?? "—")}</td>
                                    <td className="td"><Badge variant={r.status === "completed" ? "buy" : r.status === "failed" ? "sell" : "neutral"}>{r.status}</Badge></td>
                                    <td className={clsx("td text-right font-mono", Number(r.result?.total_return_pct ?? 0) >= 0 ? "text-buy" : "text-sell")}>
                                        {r.result?.total_return_pct != null ? `${Number(r.result.total_return_pct) >= 0 ? "+" : ""}${Number(r.result.total_return_pct).toFixed(2)}%` : "—"}
                                    </td>
                                    <td className="td text-slate-500 text-xs">{r.created_at ? new Date(r.created_at).toLocaleString() : "—"}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
                <div className="flex items-center justify-between px-4 py-3 border-t border-white/5">
                    <span className="text-xs text-slate-500">Page {page}</span>
                    <div className="flex gap-2">
                        <button onClick={() => setPage(Math.max(1, page - 1))} disabled={page === 1} className="btn-ghost disabled:opacity-40"><ChevronLeft className="w-4 h-4" /></button>
                        <button onClick={() => setPage(page + 1)} disabled={runList.length < 20} className="btn-ghost disabled:opacity-40"><ChevronRight className="w-4 h-4" /></button>
                    </div>
                </div>
            </div>
        </div>
    );
}
