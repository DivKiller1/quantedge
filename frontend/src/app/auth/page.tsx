"use client";

import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { register, login } from "@/lib/api";
import { useRouter } from "next/navigation";
import { Activity, Eye, EyeOff } from "lucide-react";

export default function AuthPage() {
    const router = useRouter();
    const [tab, setTab] = useState<"login" | "register">("login");
    const [form, setForm] = useState({ username: "", email: "", password: "" });
    const [showPw, setShowPw] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const mutation = useMutation({
        mutationFn: async () => {
            if (tab === "register") {
                return register(form.username, form.email, form.password);
            }
            return login(form.username, form.password);
        },
        onSuccess: (res) => {
            const token = res.data?.access_token;
            if (token) {
                localStorage.setItem("qe_token", token);
                localStorage.setItem("qe_username", res.data.username);
                router.push("/");
            } else {
                setError(res.errors?.[0]?.message ?? "Unknown error");
            }
        },
        onError: (err: any) => {
            setError(err?.response?.data?.detail ?? "Invalid credentials");
        },
    });

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        setError(null);
        mutation.mutate();
    };

    return (
        <div className="min-h-screen bg-surface-900 flex items-center justify-center p-4">
            <div className="w-full max-w-sm">
                {/* Logo */}
                <div className="flex items-center gap-2.5 justify-center mb-8">
                    <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-brand-500 to-indigo-400 flex items-center justify-center">
                        <Activity className="w-5 h-5 text-white" />
                    </div>
                    <div>
                        <p className="text-lg font-bold text-slate-100 leading-none tracking-tight">QuantEdge</p>
                        <p className="text-[11px] text-slate-500">Advisor v2</p>
                    </div>
                </div>

                {/* Card */}
                <div className="card border border-white/10">
                    {/* Tabs */}
                    <div className="flex gap-1 bg-surface-700/50 rounded-lg p-1 mb-6">
                        {(["login", "register"] as const).map((t) => (
                            <button
                                key={t}
                                onClick={() => { setTab(t); setError(null); }}
                                className={`flex-1 py-2 rounded-md text-sm font-semibold transition-colors ${tab === t ? "bg-brand-600 text-white shadow-sm" : "text-slate-400 hover:text-slate-200"
                                    }`}
                            >
                                {t === "login" ? "Sign In" : "Register"}
                            </button>
                        ))}
                    </div>

                    <form onSubmit={handleSubmit} className="space-y-4">
                        <div>
                            <label className="label">Username</label>
                            <input
                                className="input"
                                autoComplete="username"
                                required
                                value={form.username}
                                onChange={(e) => setForm({ ...form, username: e.target.value })}
                            />
                        </div>

                        {tab === "register" && (
                            <div>
                                <label className="label">Email</label>
                                <input
                                    className="input"
                                    type="email"
                                    autoComplete="email"
                                    required
                                    value={form.email}
                                    onChange={(e) => setForm({ ...form, email: e.target.value })}
                                />
                            </div>
                        )}

                        <div>
                            <label className="label">Password</label>
                            <div className="relative">
                                <input
                                    className="input pr-10"
                                    type={showPw ? "text" : "password"}
                                    autoComplete={tab === "login" ? "current-password" : "new-password"}
                                    required
                                    minLength={6}
                                    value={form.password}
                                    onChange={(e) => setForm({ ...form, password: e.target.value })}
                                />
                                <button
                                    type="button"
                                    onClick={() => setShowPw((p) => !p)}
                                    className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-500 hover:text-slate-300"
                                >
                                    {showPw ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                                </button>
                            </div>
                        </div>

                        {error && (
                            <p className="text-sm text-sell bg-sell/10 px-3 py-2 rounded-lg">{error}</p>
                        )}

                        <button type="submit" className="btn-primary w-full" disabled={mutation.isPending}>
                            {mutation.isPending ? "Please wait…" : tab === "login" ? "Sign In" : "Create Account"}
                        </button>
                    </form>
                </div>

                <p className="text-center text-xs text-slate-500 mt-6">
                    QuantEdge runs locally · your data stays on your machine
                </p>
            </div>
        </div>
    );
}
