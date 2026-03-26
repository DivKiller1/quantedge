"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { getReplayHome, runBacktest, ReplaySession } from "@/lib/api";
import Badge from "@/components/Badge";
import EmptyState from "@/components/EmptyState";
import { Rewind, Play, Plus, Calendar } from "lucide-react";

export default function ReplayPage() {
    const qc = useQueryClient();
    const [showNew, setShowNew] = useState(false);
    const [form, setForm] = useState({ strategy: "manual", start_date: "2024-01-01", end_date: "2024-12-31", symbols: "" });
    const [msg, setMsg] = useState<string | null>(null);

    const { data, isLoading, isError } = useQuery({
        queryKey: ["replay"],
        queryFn: getReplayHome,
    });

    const replay = data?.data;
    const sessions: ReplaySession[] = replay?.sessions ?? [];

    const mutation = useMutation({
        mutationFn: () =>
            runBacktest({
                strategy: form.strategy,
                start_date: form.start_date,
                end_date: form.end_date,
                symbols: form.symbols ? form.symbols.split(",").map((s) => s.trim().toUpperCase()) : undefined,
                mode: "replay",
            }),
        onSuccess: () => {
            setMsg("✅ Replay session created");
            setShowNew(false);
            qc.invalidateQueries({ queryKey: ["replay"] });
        },
        onError: (e: any) => setMsg(`❌ ${e?.response?.data?.detail ?? "Error"}`),
    });

    return (
        <div className="p-6 max-w-5xl mx-auto space-y-6 animate-fade-in">
            <div className="flex items-start justify-between">
                <div>
                    <h1 className="text-2xl font-bold text-slate-100 tracking-tight flex items-center gap-2">
                        <Rewind className="w-6 h-6 text-brand-400" /> Replay
                    </h1>
                    <p className="text-sm text-slate-400 mt-1">
                        Step through historical price action · {replay?.total_sessions ?? 0} saved sessions
                    </p>
                </div>
                <button onClick={() => setShowNew(!showNew)} className="btn-primary">
                    <Plus className="w-4 h-4" /> New Session
                </button>
            </div>

            {showNew && (
                <div className="card border border-brand-500/20 animate-slide-in">
                    <h2 className="section-title mb-4">Create Replay Session</h2>
                    <div className="grid grid-cols-2 gap-4">
                        <div>
                            <label className="label">Strategy Name</label>
                            <input className="input" value={form.strategy}
                                onChange={(e) => setForm({ ...form, strategy: e.target.value })} />
                        </div>
                        <div>
                            <label className="label">Symbols (comma-separated)</label>
                            <input className="input" placeholder="RELIANCE,TCS,INFY"
                                value={form.symbols} onChange={(e) => setForm({ ...form, symbols: e.target.value })} />
                        </div>
                        <div>
                            <label className="label">Start Date</label>
                            <input className="input" type="date" value={form.start_date}
                                onChange={(e) => setForm({ ...form, start_date: e.target.value })} />
                        </div>
                        <div>
                            <label className="label">End Date</label>
                            <input className="input" type="date" value={form.end_date}
                                onChange={(e) => setForm({ ...form, end_date: e.target.value })} />
                        </div>
                    </div>
                    {msg && <p className="text-sm mt-3">{msg}</p>}
                    <div className="flex justify-end mt-4">
                        <button className="btn-primary" onClick={() => { setMsg(null); mutation.mutate(); }}
                            disabled={mutation.isPending}>
                            {mutation.isPending ? "Creating…" : "Create Session"}
                        </button>
                    </div>
                </div>
            )}

            {isLoading ? (
                <div className="space-y-3">{[...Array(3)].map((_, i) => <div key={i} className="card h-20 animate-pulse" />)}</div>
            ) : isError ? (
                <EmptyState icon={<Rewind className="w-5 h-5" />} title="Backend offline"
                    description="Start: cd backend && uvicorn app.main:app --reload" />
            ) : sessions.length === 0 ? (
                <EmptyState icon={<Rewind className="w-5 h-5" />} title="No replay sessions yet"
                    description={replay?.description ?? "Create a session to step through historical bars."}
                    action={<button className="btn-primary" onClick={() => setShowNew(true)}><Plus className="w-4 h-4" /> Create Session</button>} />
            ) : (
                <div className="space-y-3">
                    {sessions.map((s) => (
                        <div key={s.id} className="card flex items-center justify-between hover:border-brand-500/30 border border-white/5 transition-colors">
                            <div>
                                <div className="flex items-center gap-2 mb-1">
                                    <span className="font-semibold text-slate-100 text-sm">{s.strategy}</span>
                                    <Badge variant={s.status === "queued" ? "neutral" : s.status === "done" ? "buy" : "sell"}>
                                        {s.status}
                                    </Badge>
                                </div>
                                <div className="flex items-center gap-3 text-xs text-slate-500">
                                    <span className="flex items-center gap-1">
                                        <Calendar className="w-3 h-3" /> {s.start_date} → {s.end_date}
                                    </span>
                                    {s.symbols?.length ? <span>Symbols: {s.symbols.join(", ")}</span> : null}
                                    <span>Created {new Date(s.created_at).toLocaleDateString()}</span>
                                </div>
                            </div>
                            <button className="btn-secondary text-xs">
                                <Play className="w-3.5 h-3.5" /> Open
                            </button>
                        </div>
                    ))}
                </div>
            )}

            {/* Player placeholder */}
            <div className="card border border-dashed border-white/10">
                <h2 className="section-title mb-4">Replay Player</h2>
                <div className="h-40 bg-surface-700/30 rounded-xl flex items-center justify-center mb-4">
                    <span className="text-slate-500 text-sm">Chart canvas — select a session above to load</span>
                </div>
                <div className="flex items-center gap-2">
                    {["|◀", "◀◀", "◀", "▶", "▶▶", "▶|"].map((c) => (
                        <button key={c} className="btn-ghost text-lg w-9 h-9 rounded-lg font-mono" title={c}>{c}</button>
                    ))}
                    <div className="flex-1 h-1.5 bg-surface-700 rounded-full ml-2">
                        <div className="w-1/3 h-full bg-brand-500 rounded-full" />
                    </div>
                </div>
            </div>
        </div>
    );
}
