"use client";

import { useQuery } from "@tanstack/react-query";
import { getCalendar } from "@/lib/api";
import EmptyState from "@/components/EmptyState";
import Badge from "@/components/Badge";
import { CalendarDays, Clock } from "lucide-react";
import { format, parseISO, isToday, isFuture } from "date-fns";

export default function CalendarPage() {
    const { data, isLoading } = useQuery({
        queryKey: ["calendar"],
        queryFn: getCalendar,
    });

    const events = data?.data ?? [];

    return (
        <div className="p-6 max-w-4xl mx-auto space-y-6 animate-fade-in">
            <div>
                <h1 className="text-2xl font-bold text-slate-100 tracking-tight flex items-center gap-2">
                    <CalendarDays className="w-6 h-6 text-brand-400" />
                    Economic Calendar
                </h1>
                <p className="text-sm text-slate-400 mt-1">Upcoming events, earnings & dividends — GET /v1/calendar/</p>
            </div>

            <div className="card">
                {isLoading ? (
                    <div className="space-y-3">
                        {[...Array(6)].map((_, i) => (
                            <div key={i} className="flex gap-4 p-3 rounded-lg bg-surface-700 animate-pulse">
                                <div className="w-16 h-10 bg-surface-600 rounded" />
                                <div className="flex-1 space-y-2">
                                    <div className="h-4 bg-surface-600 rounded w-40" />
                                    <div className="h-3 bg-surface-600 rounded w-24" />
                                </div>
                            </div>
                        ))}
                    </div>
                ) : events.length === 0 ? (
                    <EmptyState
                        icon={<CalendarDays className="w-5 h-5" />}
                        title="No upcoming events"
                        description="Economic events, earnings dates, and dividend schedules will appear here once the backend populates the calendar."
                    />
                ) : (
                    <div className="space-y-2">
                        {events.map((ev: any, i) => {
                            let date: Date | null = null;
                            try { date = parseISO(ev.date); } catch { }
                            const upcoming = date && isFuture(date);
                            const today = date && isToday(date);

                            return (
                                <div
                                    key={i}
                                    className={`flex items-start gap-4 p-3 rounded-lg border transition-colors ${today ? "bg-brand-600/10 border-brand-500/20" : "border-transparent hover:bg-surface-700"
                                        }`}
                                >
                                    <div className="w-14 shrink-0 text-center">
                                        {date ? (
                                            <>
                                                <p className="text-xs text-slate-500">{format(date, "MMM")}</p>
                                                <p className="text-lg font-bold text-slate-100 leading-none">{format(date, "dd")}</p>
                                            </>
                                        ) : (
                                            <Clock className="w-5 h-5 text-slate-500 mx-auto" />
                                        )}
                                    </div>
                                    <div className="flex-1">
                                        <p className="text-sm font-semibold text-slate-200">{ev.title}</p>
                                        <p className="text-xs text-slate-500 mt-0.5">{ev.country ?? "India"}</p>
                                    </div>
                                    <div className="flex flex-col items-end gap-1">
                                        <Badge variant={today ? "buy" : upcoming ? "neutral" : "default"}>
                                            {today ? "Today" : ev.type ?? "Event"}
                                        </Badge>
                                    </div>
                                </div>
                            );
                        })}
                    </div>
                )}
            </div>
        </div>
    );
}
