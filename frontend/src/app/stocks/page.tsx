"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { listStocks } from "@/lib/api";
import Badge from "@/components/Badge";
import EmptyState from "@/components/EmptyState";
import { Database, Search, ChevronLeft, ChevronRight } from "lucide-react";

export default function StocksPage() {
    const [page, setPage] = useState(1);
    const [search, setSearch] = useState("");
    const [sectorFilter, setSectorFilter] = useState("");
    const PER_PAGE = 50;

    const { data, isLoading, isError } = useQuery({
        queryKey: ["stocks", page, search, sectorFilter],
        queryFn: () => listStocks(page, PER_PAGE, sectorFilter || undefined, search || undefined),
    });

    const stocks = data?.data ?? [];
    const total = (data?.meta?.total as number) ?? 0;

    return (
        <div className="p-6 max-w-6xl mx-auto space-y-6 animate-fade-in">
            <div>
                <h1 className="text-2xl font-bold text-slate-100 tracking-tight flex items-center gap-2">
                    <Database className="w-6 h-6 text-brand-400" /> Stocks Universe
                </h1>
                <p className="text-sm text-slate-400 mt-1">
                    {total > 0 ? `${total} active stocks` : "Nifty 500 watch-list"} · GET /v1/stocks/
                </p>
            </div>

            {/* Search & filter bar */}
            <div className="card flex flex-wrap gap-3 items-end">
                <div className="flex-1 min-w-[180px]">
                    <label className="label">Search</label>
                    <div className="relative">
                        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-500" />
                        <input
                            className="input pl-9"
                            placeholder="Symbol or company…"
                            value={search}
                            onChange={(e) => { setSearch(e.target.value); setPage(1); }}
                        />
                    </div>
                </div>
                <div>
                    <label className="label">Sector</label>
                    <input
                        className="input w-40"
                        placeholder="e.g. IT, Banking"
                        value={sectorFilter}
                        onChange={(e) => { setSectorFilter(e.target.value); setPage(1); }}
                    />
                </div>
                {(search || sectorFilter) && (
                    <button className="btn-ghost" onClick={() => { setSearch(""); setSectorFilter(""); setPage(1); }}>
                        Clear
                    </button>
                )}
            </div>

            <div className="card overflow-hidden">
                <div className="overflow-x-auto">
                    <table className="w-full">
                        <thead className="border-b border-white/5">
                            <tr>
                                <th className="th">Symbol</th>
                                <th className="th">Company</th>
                                <th className="th">Sector</th>
                                <th className="th text-right">Nifty Wt %</th>
                                <th className="th">F&O</th>
                                <th className="th">Status</th>
                                <th className="th">Added</th>
                            </tr>
                        </thead>
                        <tbody>
                            {isLoading ? (
                                [...Array(10)].map((_, i) => (
                                    <tr key={i}>{[...Array(7)].map((__, j) => (
                                        <td key={j} className="td"><div className="h-4 bg-surface-700 rounded animate-pulse" /></td>
                                    ))}</tr>
                                ))
                            ) : isError ? (
                                <tr><td colSpan={7}>
                                    <EmptyState icon={<Database className="w-5 h-5" />} title="Failed to load stocks"
                                        description="Make sure the backend is running: uvicorn app.main:app --reload" />
                                </td></tr>
                            ) : stocks.length === 0 ? (
                                <tr><td colSpan={7}>
                                    <EmptyState icon={<Database className="w-5 h-5" />} title="No stocks found"
                                        description={search || sectorFilter ? "Try a different filter." : "Run the ingestion script to populate the stocks table."} />
                                </td></tr>
                            ) : stocks.map((s: any) => (
                                <tr key={s.symbol} className="border-t border-white/5 table-row-hover">
                                    <td className="td font-mono font-bold text-slate-100">{s.symbol}</td>
                                    <td className="td text-slate-300 truncate max-w-[200px]">{s.company_name || "—"}</td>
                                    <td className="td">{s.sector ? <Badge variant="default">{s.sector}</Badge> : "—"}</td>
                                    <td className="td text-right font-mono text-sm">
                                        {s.nifty_weight != null ? (parseFloat(s.nifty_weight) * 100).toFixed(3) : "—"}
                                    </td>
                                    <td className="td">{s.is_fo ? <Badge variant="neutral">F&O</Badge> : <span className="text-slate-600 text-xs">—</span>}</td>
                                    <td className="td"><Badge variant={s.is_active ? "buy" : "sell"}>{s.is_active ? "Active" : "Inactive"}</Badge></td>
                                    <td className="td text-slate-500 text-xs">{s.added_date ?? "—"}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
                <div className="flex items-center justify-between px-4 py-3 border-t border-white/5">
                    <span className="text-xs text-slate-500">{total} stocks · page {page}</span>
                    <div className="flex gap-2">
                        <button onClick={() => setPage(Math.max(1, page - 1))} disabled={page === 1} className="btn-ghost disabled:opacity-40">
                            <ChevronLeft className="w-4 h-4" />
                        </button>
                        <button onClick={() => setPage(page + 1)} disabled={stocks.length < PER_PAGE} className="btn-ghost disabled:opacity-40">
                            <ChevronRight className="w-4 h-4" />
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
}
