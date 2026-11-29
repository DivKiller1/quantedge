"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { getRankedSignals } from "@/lib/api";
import Badge from "@/components/Badge";
import EmptyState from "@/components/EmptyState";
import { TrendingUp, Filter, ChevronUp, ChevronDown } from "lucide-react";
import clsx from "clsx";

const HORIZONS = ["10d", "1m", "3m", "1y"];
const SIGNAL_TYPES = ["BUY", "SELL", "NEUTRAL"] as const;

export default function SignalsPage() {
    const [horizon, setHorizon] = useState("10d");
    const [minConf, setMinConf] = useState(0.5);
    const [sector, setSector] = useState("");
    const [signalType, setSignalType] = useState("");

    const { data, isLoading, isError } = useQuery({
        queryKey: ["signals", "ranked", { horizon, minConf, sector, signalType }],
        queryFn: () =>
            getRankedSignals({
                horizon,
                min_confidence: minConf,
                sector: sector || undefined,
                signal_type: signalType || undefined,
            }),
    });

    const signals = data?.data ?? [];

    return (
        <div className="p-6 max-w-7xl mx-auto space-y-6 animate-fade-in">
            {/* Header */}
            <div>
                <h1 className="text-2xl font-bold text-slate-100 tracking-tight flex items-center gap-2">
                    <TrendingUp className="w-6 h-6 text-brand-400" />
                    AI Signals
                </h1>
                <p className="text-sm text-slate-400 mt-1">Ranked predictions across Nifty stocks</p>
            </div>

            {/* Filters */}
            <div className="card flex flex-wrap items-end gap-4">
                <Filter className="w-4 h-4 text-slate-500 shrink-0 self-center" />

                {/* Horizon tabs */}
                <div>
                    <label className="label">Horizon</label>
                    <div className="flex gap-1">
                        {HORIZONS.map((h) => (
                            <button
                                key={h}
                                onClick={() => setHorizon(h)}
                                className={clsx(
                                    "px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors",
                                    horizon === h
                                        ? "bg-brand-600 text-white"
                                        : "bg-surface-700 text-slate-400 hover:text-slate-100"
                                )}
                            >
                                {h}
                            </button>
                        ))}
                    </div>
                </div>

                {/* Min confidence */}
                <div className="flex-1 min-w-[180px] max-w-xs">
                    <label className="label">Min Confidence: {(minConf * 100).toFixed(0)}%</label>
                    <input
                        type="range"
                        min={0} max={1} step={0.05}
                        value={minConf}
                        onChange={(e) => setMinConf(parseFloat(e.target.value))}
                        className="w-full accent-brand-500"
                    />
                </div>

                {/* Sector */}
                <div>
                    <label className="label">Sector</label>
                    <input
                        className="input w-40"
                        placeholder="e.g. IT, Banking"
                        value={sector}
                        onChange={(e) => setSector(e.target.value)}
                    />
                </div>

                {/* Signal type */}
                <div>
                    <label className="label">Signal Type</label>
                    <div className="flex gap-1">
                        <button
                            onClick={() => setSignalType("")}
                            className={clsx(
                                "px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors",
                                signalType === "" ? "bg-surface-600 text-slate-200 border border-white/20" : "bg-surface-700 text-slate-400 hover:text-slate-100"
                            )}
                        >
                            All
                        </button>
                        {SIGNAL_TYPES.map((t) => (
                            <button
                                key={t}
                                onClick={() => setSignalType(t === signalType ? "" : t)}
                                className={clsx(
                                    "px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors",
                                    signalType === t
                                        ? t === "BUY" ? "bg-buy/20 text-buy border border-buy/30" : t === "SELL" ? "bg-sell/20 text-sell border border-sell/30" : "bg-neutral/20 text-neutral border border-neutral/30"
                                        : "bg-surface-700 text-slate-400 hover:text-slate-100"
                                )}
                            >
                                {t}
                            </button>
                        ))}
                    </div>
                </div>
            </div>

            {/* Table */}
            <div className="card overflow-hidden">
                <div className="overflow-x-auto">
                    <table className="w-full">
                        <thead className="border-b border-white/5">
                            <tr>
                                <th className="th">Symbol</th>
                                <th className="th">Company</th>
                                <th className="th">Sector</th>
                                <th className="th">Signal</th>
                                <th className="th text-right">Confidence</th>
                                <th className="th text-right">Current ₹</th>
                                <th className="th text-right">Target ₹</th>
                                <th className="th text-right">Stop ₹</th>
                                <th className="th">Regime</th>
                                <th className="th">Model</th>
                            </tr>
                        </thead>
                        <tbody>
                            {isLoading ? (
                                [...Array(8)].map((_, i) => (
                                    <tr key={i}>
                                        {[...Array(10)].map((__, j) => (
                                            <td key={j} className="td">
                                                <div className="h-4 bg-surface-700 rounded animate-pulse" />
                                            </td>
                                        ))}
                                    </tr>
                                ))
                            ) : isError ? (
                                <tr>
                                    <td colSpan={10}>
                                        <EmptyState icon={<TrendingUp className="w-5 h-5" />} title="Failed to load signals" description="Could not reach the backend API." />
                                    </td>
                                </tr>
                            ) : signals.length === 0 ? (
                                <tr>
                                    <td colSpan={10}>
                                        <EmptyState
                                            icon={<TrendingUp className="w-5 h-5" />}
                                            title="No signals match your filters"
                                            description="Signals will appear when the inference pipeline runs. Try lowering the confidence threshold."
                                        />
                                    </td>
                                </tr>
                            ) : (
                                signals.map((s: any, i) => {
                                    const sigNum = parseFloat(s.signal);
                                    const direction = sigNum > 0.1 ? "buy" : sigNum < -0.1 ? "sell" : "neutral";
                                    return (
                                        <tr key={i} className="border-t border-white/5 table-row-hover animate-slide-in">
                                            <td className="td font-mono font-bold text-slate-100">{s.symbol}</td>
                                            <td className="td text-slate-400 truncate max-w-[140px]">{s.company_name ?? "—"}</td>
                                            <td className="td">
                                                {s.sector ? (
                                                    <Badge variant="default">{s.sector}</Badge>
                                                ) : "—"}
                                            </td>
                                            <td className="td">
                                                <Badge variant={direction as any}>
                                                    {direction.toUpperCase()} {sigNum != null ? `(${sigNum.toFixed(2)})` : ""}
                                                </Badge>
                                            </td>
                                            <td className="td text-right">
                                                <ConfBar value={s.confidence} />
                                            </td>
                                            <td className="td text-right font-mono text-sm">₹{Number(s.current_price ?? 0).toFixed(2)}</td>
                                            <td className="td text-right font-mono text-sm text-buy">₹{Number(s.target_price ?? 0).toFixed(2)}</td>
                                            <td className="td text-right font-mono text-sm text-sell">₹{Number(s.stop_loss ?? 0).toFixed(2)}</td>
                                            <td className="td"><span className="text-xs text-slate-400">{s.regime ?? "—"}</span></td>
                                            <td className="td"><span className="text-xs text-slate-500 font-mono">{s.model_used ?? "—"}</span></td>
                                        </tr>
                                    );
                                })
                            )}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    );
}

function ConfBar({ value }: { value?: number }) {
    const pct = value != null ? Math.round(value * 100) : 0;
    return (
        <div className="flex items-center gap-2 justify-end">
            <div className="w-16 h-1.5 bg-surface-600 rounded-full overflow-hidden">
                <div
                    className={clsx("h-full rounded-full", pct >= 70 ? "bg-buy" : pct >= 50 ? "bg-neutral" : "bg-sell")}
                    style={{ width: `${pct}%` }}
                />
            </div>
            <span className="text-xs font-semibold text-slate-300 w-8 text-right">{pct}%</span>
        </div>
    );
}
