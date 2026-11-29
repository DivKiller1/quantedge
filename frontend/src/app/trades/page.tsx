"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { createTrade, listTrades, CreateTradePayload, Trade } from "@/lib/api";
import Badge from "@/components/Badge";
import EmptyState from "@/components/EmptyState";
import { ArrowLeftRight, Plus, X, ChevronLeft, ChevronRight, ExternalLink } from "lucide-react";
import clsx from "clsx";

const HORIZONS = ["10d", "1m", "3m", "1y"];

export default function TradesPage() {
    const qc = useQueryClient();
    const [showForm, setShowForm] = useState(false);
    const [filterStatus, setFilterStatus] = useState<string | undefined>(undefined);
    const [page, setPage] = useState(1);
    const [form, setForm] = useState<CreateTradePayload>({
        symbol: "", direction: "LONG", entry_price: 0, quantity: 1,
        horizon: "10d", stop_loss_entry: undefined, target_entry: undefined, notes: "",
    });
    const [submitMsg, setSubmitMsg] = useState<string | null>(null);

    const tradesQuery = useQuery({
        queryKey: ["trades", page, filterStatus],
        queryFn: () => listTrades(page, 50, filterStatus),
    });

    const trades: Trade[] = tradesQuery.data?.data ?? [];
    const total = (tradesQuery.data?.meta?.total as number) ?? 0;

    const mutation = useMutation({
        mutationFn: (payload: CreateTradePayload) => createTrade(payload),
        onSuccess: (res) => {
            if (res.errors?.length) {
                setSubmitMsg(`⚠️ ${res.errors[0].message}`);
            } else {
                setSubmitMsg("✅ Trade logged successfully");
                setShowForm(false);
                setForm({ symbol: "", direction: "LONG", entry_price: 0, quantity: 1, horizon: "10d" });
                qc.invalidateQueries({ queryKey: ["trades"] });
                qc.invalidateQueries({ queryKey: ["portfolio"] });
            }
        },
        onError: (err: any) =>
            setSubmitMsg(`❌ ${err?.response?.data?.detail ?? "Network error"}`),
    });

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        setSubmitMsg(null);
        mutation.mutate(form);
    };

    return (
        <div className="p-6 max-w-6xl mx-auto space-y-6 animate-fade-in">
            {/* Header */}
            <div className="flex items-start justify-between">
                <div>
                    <h1 className="text-2xl font-bold text-slate-100 tracking-tight flex items-center gap-2">
                        <ArrowLeftRight className="w-6 h-6 text-brand-400" /> Trades
                    </h1>
                    <p className="text-sm text-slate-400 mt-1">
                        {total > 0 ? `${total} total trades` : "Log and track your trades"}
                    </p>
                </div>
                <button onClick={() => { setShowForm(!showForm); setSubmitMsg(null); }} className="btn-primary">
                    <Plus className="w-4 h-4" />
                    {showForm ? "Cancel" : "Log Trade"}
                </button>
            </div>

            {/* Create Trade Form */}
            {showForm && (
                <div className="card border border-brand-500/20 animate-slide-in">
                    <div className="flex items-center justify-between mb-5">
                        <h2 className="section-title">New Trade</h2>
                        <button onClick={() => setShowForm(false)} className="btn-ghost p-1"><X className="w-4 h-4" /></button>
                    </div>
                    <form onSubmit={handleSubmit} className="grid grid-cols-2 md:grid-cols-3 gap-4">
                        <div>
                            <label className="label">Symbol *</label>
                            <input className="input" required value={form.symbol}
                                onChange={(e) => setForm({ ...form, symbol: e.target.value.toUpperCase() })}
                                placeholder="RELIANCE" />
                        </div>
                        <div>
                            <label className="label">Direction *</label>
                            <div className="flex gap-2">
                                {(["LONG", "SHORT"] as const).map((d) => (
                                    <button key={d} type="button" onClick={() => setForm({ ...form, direction: d })}
                                        className={clsx("flex-1 py-2 rounded-lg text-sm font-semibold border transition-colors",
                                            form.direction === d
                                                ? d === "LONG" ? "bg-buy/15 text-buy border-buy/30" : "bg-sell/15 text-sell border-sell/30"
                                                : "bg-surface-700 text-slate-400 border-white/10 hover:text-slate-200"
                                        )}>{d}</button>
                                ))}
                            </div>
                        </div>
                        <div>
                            <label className="label">Horizon</label>
                            <div className="flex gap-1">
                                {HORIZONS.map((h) => (
                                    <button key={h} type="button" onClick={() => setForm({ ...form, horizon: h })}
                                        className={clsx("flex-1 py-1.5 rounded-lg text-xs font-semibold transition-colors",
                                            form.horizon === h ? "bg-brand-600 text-white" : "bg-surface-700 text-slate-400 hover:text-slate-200"
                                        )}>{h}</button>
                                ))}
                            </div>
                        </div>
                        <div>
                            <label className="label">Entry Price ₹ *</label>
                            <input className="input" type="number" required min={0.01} step={0.01}
                                value={form.entry_price || ""}
                                onChange={(e) => setForm({ ...form, entry_price: parseFloat(e.target.value) })} />
                        </div>
                        <div>
                            <label className="label">Quantity *</label>
                            <input className="input" type="number" required min={1}
                                value={form.quantity || ""}
                                onChange={(e) => setForm({ ...form, quantity: parseInt(e.target.value) })} />
                        </div>
                        <div>
                            <label className="label">Stop Loss ₹</label>
                            <input className="input" type="number" min={0} step={0.01}
                                value={form.stop_loss_entry || ""}
                                onChange={(e) => setForm({ ...form, stop_loss_entry: parseFloat(e.target.value) })} />
                        </div>
                        <div>
                            <label className="label">Target ₹</label>
                            <input className="input" type="number" min={0} step={0.01}
                                value={form.target_entry || ""}
                                onChange={(e) => setForm({ ...form, target_entry: parseFloat(e.target.value) })} />
                        </div>
                        <div className="col-span-2 md:col-span-3">
                            <label className="label">Notes</label>
                            <textarea className="input h-16 resize-none" value={form.notes}
                                onChange={(e) => setForm({ ...form, notes: e.target.value })}
                                placeholder="Setup reason, catalyst…" />
                        </div>
                        {submitMsg && (
                            <div className={clsx("col-span-2 md:col-span-3 text-sm px-3 py-2 rounded-lg",
                                submitMsg.startsWith("✅") ? "bg-buy/10 text-buy" : "bg-sell/10 text-sell")}>
                                {submitMsg}
                            </div>
                        )}
                        <div className="col-span-2 md:col-span-3 flex justify-end">
                            <button type="submit" className="btn-primary" disabled={mutation.isPending}>
                                {mutation.isPending ? "Saving…" : "Submit Trade"}
                            </button>
                        </div>
                    </form>
                </div>
            )}

            {/* Filter tabs */}
            <div className="flex gap-2">
                {[undefined, "open", "closed"].map((s) => (
                    <button key={String(s)} onClick={() => { setFilterStatus(s); setPage(1); }}
                        className={clsx("px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors",
                            filterStatus === s ? "bg-brand-600 text-white" : "bg-surface-700 text-slate-400 hover:text-slate-100")}>
                        {s === undefined ? "All" : s.charAt(0).toUpperCase() + s.slice(1)}
                    </button>
                ))}
            </div>

            {/* Trades table */}
            <div className="card overflow-hidden">
                <div className="overflow-x-auto">
                    <table className="w-full">
                        <thead className="border-b border-white/5">
                            <tr>
                                <th className="th">Symbol</th>
                                <th className="th">Direction</th>
                                <th className="th">Horizon</th>
                                <th className="th text-right">Entry ₹</th>
                                <th className="th text-right">Qty</th>
                                <th className="th text-right">Target ₹</th>
                                <th className="th text-right">Stop ₹</th>
                                <th className="th text-right">P&L %</th>
                                <th className="th">Status</th>
                                <th className="th">Date</th>
                            </tr>
                        </thead>
                        <tbody>
                            {tradesQuery.isLoading ? (
                                [...Array(5)].map((_, i) => (
                                    <tr key={i}>{[...Array(10)].map((__, j) => (
                                        <td key={j} className="td"><div className="h-4 bg-surface-700 rounded animate-pulse" /></td>
                                    ))}</tr>
                                ))
                            ) : tradesQuery.isError ? (
                                <tr><td colSpan={10}>
                                    <EmptyState icon={<ArrowLeftRight className="w-5 h-5" />} title="Failed to load trades"
                                        description="Make sure the backend is running." />
                                </td></tr>
                            ) : trades.length === 0 ? (
                                <tr><td colSpan={10}>
                                    <EmptyState icon={<ArrowLeftRight className="w-5 h-5" />} title="No trades yet"
                                        description="Log your first trade using the button above." />
                                </td></tr>
                            ) : trades.map((t) => (
                                <tr key={t.id} className="border-t border-white/5 table-row-hover animate-slide-in">
                                    <td className="td font-mono font-bold text-slate-100">{t.symbol}</td>
                                    <td className="td">
                                        <Badge variant={t.direction === "LONG" ? "buy" : "sell"}>{t.direction}</Badge>
                                    </td>
                                    <td className="td text-slate-400 text-xs">{t.horizon ?? "—"}</td>
                                    <td className="td text-right font-mono">₹{Number(t.entry_price).toFixed(2)}</td>
                                    <td className="td text-right">{t.quantity}</td>
                                    <td className="td text-right font-mono text-buy text-sm">
                                        {t.target_entry ? `₹${Number(t.target_entry).toFixed(2)}` : "—"}
                                    </td>
                                    <td className="td text-right font-mono text-sell text-sm">
                                        {t.stop_loss_entry ? `₹${Number(t.stop_loss_entry).toFixed(2)}` : "—"}
                                    </td>
                                    <td className={clsx("td text-right font-mono font-semibold text-sm",
                                        t.pnl_pct != null ? (t.pnl_pct >= 0 ? "text-buy" : "text-sell") : "text-slate-500")}>
                                        {t.pnl_pct != null ? `${t.pnl_pct >= 0 ? "+" : ""}${Number(t.pnl_pct).toFixed(2)}%` : "—"}
                                    </td>
                                    <td className="td">
                                        <Badge variant={t.status === "open" ? "buy" : t.status === "closed" ? "default" : "neutral"}>
                                            {t.status}
                                        </Badge>
                                    </td>
                                    <td className="td text-slate-500 text-xs">
                                        {t.entry_date ? new Date(t.entry_date).toLocaleDateString() : "—"}
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
                {/* Pagination */}
                <div className="flex items-center justify-between px-4 py-3 border-t border-white/5">
                    <span className="text-xs text-slate-500">{total} trade{total !== 1 ? "s" : ""} · page {page}</span>
                    <div className="flex gap-2">
                        <button onClick={() => setPage(Math.max(1, page - 1))} disabled={page === 1} className="btn-ghost disabled:opacity-40">
                            <ChevronLeft className="w-4 h-4" />
                        </button>
                        <button onClick={() => setPage(page + 1)} disabled={trades.length < 50} className="btn-ghost disabled:opacity-40">
                            <ChevronRight className="w-4 h-4" />
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
}
