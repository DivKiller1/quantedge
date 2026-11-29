"use client";

import { useQuery } from "@tanstack/react-query";
import { getLearnHome, LearnCurriculum } from "@/lib/api";
import Badge from "@/components/Badge";
import EmptyState from "@/components/EmptyState";
import { BookOpen, CheckCircle, Clock, Brain, BarChart3, TrendingUp, ShieldCheck, FileText } from "lucide-react";
import clsx from "clsx";

const ICONS: Record<string, React.ReactNode> = {
    signals: <TrendingUp className="w-5 h-5" />,
    setups: <BarChart3 className="w-5 h-5" />,
    ml_models: <Brain className="w-5 h-5" />,
    risk: <ShieldCheck className="w-5 h-5" />,
    postmortems: <FileText className="w-5 h-5" />,
};

export default function LearnPage() {
    const { data, isLoading, isError } = useQuery({
        queryKey: ["learn"],
        queryFn: getLearnHome,
    });

    const learn = data?.data;
    const curriculum: LearnCurriculum[] = learn?.curriculum ?? [];

    return (
        <div className="p-6 max-w-4xl mx-auto space-y-6 animate-fade-in">
            <div className="flex items-start justify-between">
                <div>
                    <h1 className="text-2xl font-bold text-slate-100 tracking-tight flex items-center gap-2">
                        <BookOpen className="w-6 h-6 text-brand-400" /> Learn
                    </h1>
                    <p className="text-sm text-slate-400 mt-1">
                        AI-curated lessons · {learn?.postmortem_count ?? 0} postmortems generated
                    </p>
                </div>
                {learn?.status && (
                    <Badge variant={learn.status === "available" ? "buy" : "stub"}>
                        {learn.status}
                    </Badge>
                )}
            </div>

            {isLoading ? (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {[...Array(5)].map((_, i) => <div key={i} className="card h-36 animate-pulse bg-surface-700/40" />)}
                </div>
            ) : isError ? (
                <EmptyState icon={<BookOpen className="w-5 h-5" />} title="Backend offline"
                    description="Start: cd backend && uvicorn app.main:app --reload" />
            ) : (
                <>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        {curriculum.map((item) => (
                            <div key={item.id}
                                className={clsx("card border transition-all",
                                    item.status === "available" ? "border-white/5 hover:border-brand-500/30 cursor-pointer" : "border-dashed border-white/10")}>
                                <div className="flex items-start justify-between mb-3">
                                    <div className="flex items-center gap-2.5">
                                        <div className="w-8 h-8 rounded-lg bg-brand-600/15 text-brand-400 flex items-center justify-center">
                                            {ICONS[item.id] ?? <BookOpen className="w-4 h-4" />}
                                        </div>
                                        <h3 className="font-semibold text-slate-100 text-sm">{item.title}</h3>
                                    </div>
                                    <Badge variant={item.status === "available" ? "buy" : "stub"}>
                                        {item.status === "dynamic" && item.postmortem_count !== undefined
                                            ? `${item.postmortem_count} ready`
                                            : item.status}
                                    </Badge>
                                </div>
                                <p className="text-xs text-slate-400 mb-3">{item.description}</p>
                                <div className="flex flex-wrap gap-1">
                                    {item.topics.map((t) => (
                                        <span key={t} className="text-[10px] bg-surface-700 text-slate-400 px-2 py-0.5 rounded-full">{t}</span>
                                    ))}
                                </div>
                            </div>
                        ))}
                    </div>

                    <div className="card border border-dashed border-white/10">
                        <div className="flex items-center gap-2 mb-3">
                            <FileText className="w-4 h-4 text-brand-400" />
                            <h2 className="section-title">Post-Mortems</h2>
                            {learn?.postmortem_count !== undefined && (
                                <Badge variant={learn.postmortem_count > 0 ? "buy" : "neutral"}>
                                    {learn.postmortem_count} available
                                </Badge>
                            )}
                        </div>
                        {learn?.postmortem_count === 0 ? (
                            <p className="text-sm text-slate-400">
                                Post-mortems are auto-generated when you close a trade. Log a trade and close it to get personalized lessons.
                            </p>
                        ) : (
                            <p className="text-sm text-slate-400">
                                Navigate to Trades → click a closed trade → view postmortem for AI-generated lesson cards.
                            </p>
                        )}
                    </div>
                </>
            )}
        </div>
    );
}
