"use client";

import { useQuery } from "@tanstack/react-query";
import { getHealth } from "@/lib/api";
import clsx from "clsx";

export default function HealthBadge() {
    const { data, isError } = useQuery({
        queryKey: ["health"],
        queryFn: getHealth,
        refetchInterval: 30_000,
    });

    const ok = !isError && data?.status === "ok";

    return (
        <div className="flex items-center gap-2">
            <span
                className={clsx(
                    "w-2 h-2 rounded-full shrink-0",
                    ok ? "bg-buy animate-pulse2" : "bg-sell animate-pulse2"
                )}
            />
            <div className="flex flex-col">
                <span className="text-[11px] font-medium text-slate-400">
                    {ok ? "API Online" : "API Offline"}
                </span>
                {data?.version && (
                    <span className="text-[10px] text-slate-600">v{data.version}</span>
                )}
            </div>
        </div>
    );
}
