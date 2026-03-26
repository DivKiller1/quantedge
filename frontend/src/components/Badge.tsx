import clsx from "clsx";
import { ReactNode } from "react";

interface BadgeProps {
    variant?: "buy" | "sell" | "neutral" | "stub" | "default";
    children: ReactNode;
    className?: string;
}

const VARIANTS = {
    buy: "bg-buy/10 text-buy border border-buy/20",
    sell: "bg-sell/10 text-sell border border-sell/20",
    neutral: "bg-neutral/10 text-neutral border border-neutral/20",
    stub: "bg-amber-500/10 text-amber-400 border border-amber-500/20",
    default: "bg-surface-600 text-slate-300 border border-white/10",
};

export default function Badge({ variant = "default", children, className }: BadgeProps) {
    return (
        <span
            className={clsx(
                "inline-flex items-center px-2 py-0.5 rounded-md text-[11px] font-semibold tracking-wide",
                VARIANTS[variant],
                className
            )}
        >
            {children}
        </span>
    );
}
