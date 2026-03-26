"use client";

import { useQuery } from "@tanstack/react-query";
import { getPortfolio } from "@/lib/api";
import Badge from "@/components/Badge";
import EmptyState from "@/components/EmptyState";
import StatCard from "@/components/StatCard";
import { Briefcase, AlertCircle, TrendingUp } from "lucide-react";

export default function PortfolioPage() {
    const { data, isLoading, isError } = useQuery({
        queryKey: ["portfolio"],
        queryFn: getPortfolio,
    });

    const portfolio = data?.data;
    const stubError = data?.errors?.length && data.errors[0]?.message === "Not implemented yet";

    return (
        <div className="p-6 max-w-5xl mx-auto space-y-6 animate-fade-in">
            <div>
                <h1 className="text-2xl font-bold text-slate-100 tracking-tight flex items-center gap-2">
                    <Briefcase className="w-6 h-6 text-brand-400" />
                    Portfolio
                </h1>
                <p className="text-sm text-slate-400 mt-1">Positions, P&L and holdings via GET /v1/portfolio/</p>
            </div>

            {stubError ? (
                <>
                    <div className="stub-banner">
                        <AlertCircle className="w-4 h-4 shrink-0" />
                        <span>
                            <strong className="text-amber-300">Backend stub</strong> — GET /v1/portfolio/ not yet implemented.
                            P&L and position data will appear here once the portfolio router is wired up.
                        </span>
                    </div>

                    {/* Preview skeleton */}
                    <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                        <StatCard label="Total Value" value="₹—" sub="Pending implementation" icon={<Briefcase className="w-4 h-4" />} />
                        <StatCard label="Unrealized P&L" value="—" sub="Open positions" icon={<TrendingUp className="w-4 h-4" />} />
                        <StatCard label="Open Positions" value="—" sub="Active holdings" icon={<TrendingUp className="w-4 h-4" />} />
                    </div>

                    <div className="card">
                        <h2 className="section-title mb-4">Positions</h2>
                        <table className="w-full">
                            <thead className="border-b border-white/5">
                                <tr>
                                    <th className="th">Symbol</th>
                                    <th className="th text-right">Quantity</th>
                                    <th className="th text-right">Avg Price ₹</th>
                                    <th className="th text-right">Current ₹</th>
                                    <th className="th text-right">P&L</th>
                                    <th className="th">Updated</th>
                                </tr>
                            </thead>
                            <tbody>
                                {[...Array(5)].map((_, i) => (
                                    <tr key={i} className="border-t border-white/5">
                                        {[...Array(6)].map((__, j) => (
                                            <td key={j} className="td"><div className="h-4 bg-surface-700/60 rounded animate-pulse" /></td>
                                        ))}
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                        <EmptyState title="Positions will appear here" description="Implement GET /v1/portfolio/ in the backend." />
                    </div>
                </>
            ) : isLoading ? (
                <div className="space-y-4">
                    {[...Array(3)].map((_, i) => <div key={i} className="h-16 bg-surface-700 rounded-xl animate-pulse" />)}
                </div>
            ) : isError ? (
                <EmptyState icon={<AlertCircle className="w-5 h-5" />} title="Failed to load portfolio" description="Could not reach /v1/portfolio/" />
            ) : portfolio ? (
                <>
                    <div className="grid grid-cols-3 gap-4">
                        <StatCard label="Portfolio" value={portfolio.name} sub={portfolio.base_currency} icon={<Briefcase className="w-4 h-4" />} />
                        <StatCard label="Positions" value={portfolio.positions?.length ?? 0} icon={<TrendingUp className="w-4 h-4" />} />
                        <StatCard label="Created" value={new Date(portfolio.created_at).toLocaleDateString()} icon={<TrendingUp className="w-4 h-4" />} />
                    </div>
                    <div className="card overflow-hidden">
                        <h2 className="section-title mb-4">Positions</h2>
                        <table className="w-full">
                            <thead className="border-b border-white/5">
                                <tr>
                                    <th className="th">Symbol</th>
                                    <th className="th text-right">Quantity</th>
                                    <th className="th text-right">Avg Price ₹</th>
                                    <th className="th">Updated</th>
                                </tr>
                            </thead>
                            <tbody>
                                {portfolio.positions?.length === 0 ? (
                                    <tr><td colSpan={4}><EmptyState title="No open positions" description="Log a trade to open a position." /></td></tr>
                                ) : portfolio.positions?.map((p: any) => (
                                    <tr key={p.id} className="border-t border-white/5 table-row-hover">
                                        <td className="td font-mono font-bold">{p.symbol}</td>
                                        <td className="td text-right">{p.quantity}</td>
                                        <td className="td text-right font-mono">₹{Number(p.avg_price).toFixed(2)}</td>
                                        <td className="td text-slate-500 text-xs">{new Date(p.updated_at).toLocaleString()}</td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </>
            ) : null}
        </div>
    );
}
