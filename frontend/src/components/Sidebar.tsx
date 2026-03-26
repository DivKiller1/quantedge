"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
    LayoutDashboard,
    TrendingUp,
    Database,
    Briefcase,
    ArrowLeftRight,
    FlaskConical,
    TestTube2,
    BarChart3,
    CalendarDays,
    BookOpen,
    Rewind,
    Activity,
    ChevronRight,
} from "lucide-react";
import clsx from "clsx";
import HealthBadge from "./HealthBadge";

const NAV = [
    { href: "/", label: "Dashboard", icon: LayoutDashboard },
    { href: "/signals", label: "Signals", icon: TrendingUp },
    { href: "/stocks", label: "Stocks", icon: Database },
    { href: "/portfolio", label: "Portfolio", icon: Briefcase },
    { href: "/trades", label: "Trades", icon: ArrowLeftRight },
    { href: "/backtest", label: "Backtest", icon: FlaskConical },
    { href: "/paper", label: "Paper Trading", icon: TestTube2 },
    { href: "/market", label: "Market", icon: BarChart3 },
    { href: "/calendar", label: "Calendar", icon: CalendarDays },
    { href: "/learn", label: "Learn", icon: BookOpen },
    { href: "/replay", label: "Replay", icon: Rewind },
];

export default function Sidebar() {
    const path = usePathname();

    return (
        <aside className="fixed top-0 left-0 h-screen w-[220px] bg-surface-800 border-r border-white/5 flex flex-col z-40">
            {/* Logo */}
            <div className="px-5 py-5 border-b border-white/5">
                <div className="flex items-center gap-2.5">
                    <div className="w-7 h-7 rounded-lg bg-gradient-to-br from-brand-500 to-indigo-400 flex items-center justify-center">
                        <Activity className="w-4 h-4 text-white" />
                    </div>
                    <div>
                        <p className="text-sm font-bold text-slate-100 leading-none tracking-tight">QuantEdge</p>
                        <p className="text-[10px] text-slate-500 mt-0.5">Advisor v2</p>
                    </div>
                </div>
            </div>

            {/* Nav */}
            <nav className="flex-1 overflow-y-auto py-3 px-2 space-y-0.5">
                {NAV.map(({ href, label, icon: Icon }) => {
                    const active = href === "/" ? path === "/" : path.startsWith(href);
                    return (
                        <Link
                            key={href}
                            href={href}
                            className={clsx(
                                "flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-all duration-150 group",
                                active
                                    ? "bg-brand-600/20 text-brand-300 border border-brand-500/20"
                                    : "text-slate-400 hover:text-slate-100 hover:bg-surface-700"
                            )}
                        >
                            <Icon
                                className={clsx(
                                    "w-4 h-4 shrink-0 transition-colors",
                                    active ? "text-brand-400" : "text-slate-500 group-hover:text-slate-300"
                                )}
                            />
                            <span className="flex-1 truncate">{label}</span>
                            {active && <ChevronRight className="w-3 h-3 text-brand-500 shrink-0" />}
                        </Link>
                    );
                })}
            </nav>

            {/* Footer */}
            <div className="px-4 py-3 border-t border-white/5 space-y-2">
                <Link
                    href="/auth"
                    className={clsx(
                        "flex items-center gap-2 text-xs text-slate-500 hover:text-slate-300 transition-colors",
                        path === "/auth" && "text-brand-400"
                    )}
                >
                    <span className="w-4 h-4 text-center">⚙</span> Account / Login
                </Link>
                <HealthBadge />
            </div>
        </aside>
    );
}
