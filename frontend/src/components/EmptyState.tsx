import { ReactNode } from "react";
import clsx from "clsx";

interface EmptyStateProps {
    icon?: ReactNode;
    title: string;
    description?: string;
    action?: ReactNode;
    className?: string;
}

export default function EmptyState({ icon, title, description, action, className }: EmptyStateProps) {
    return (
        <div className={clsx("flex flex-col items-center justify-center py-16 px-6 text-center animate-fade-in", className)}>
            {icon && (
                <div className="w-12 h-12 rounded-2xl bg-surface-700 border border-white/5 flex items-center justify-center text-slate-500 mb-4">
                    {icon}
                </div>
            )}
            <p className="text-sm font-semibold text-slate-300">{title}</p>
            {description && <p className="text-xs text-slate-500 mt-1 max-w-xs">{description}</p>}
            {action && <div className="mt-4">{action}</div>}
        </div>
    );
}
