import { ReactNode } from "react";
import clsx from "clsx";

interface StatCardProps {
    label: string;
    value: string | number;
    sub?: string;
    icon?: ReactNode;
    delta?: number;
    className?: string;
}

export default function StatCard({ label, value, sub, icon, delta, className }: StatCardProps) {
    return (
        <div className={clsx("card flex flex-col gap-2 animate-fade-in", className)}>
            <div className="flex items-start justify-between">
                <span className="text-xs font-medium text-slate-500 uppercase tracking-wider">{label}</span>
                {icon && (
                    <div className="w-8 h-8 rounded-lg bg-brand-600/15 flex items-center justify-center text-brand-400 shrink-0">
                        {icon}
                    </div>
                )}
            </div>
            <div>
                <p className="text-2xl font-bold text-slate-100 tracking-tight">{value}</p>
                {sub && <p className="text-xs text-slate-500 mt-0.5">{sub}</p>}
            </div>
            {delta !== undefined && (
                <div className={clsx("text-xs font-semibold", delta >= 0 ? "text-buy" : "text-sell")}>
                    {delta >= 0 ? "▲" : "▼"} {Math.abs(delta).toFixed(2)}%
                </div>
            )}
        </div>
    );
}
