import axios from "axios";

export const api = axios.create({
    baseURL: process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000",
    timeout: 20_000,
    headers: { "Content-Type": "application/json" },
});

// Attach JWT token from localStorage if present
api.interceptors.request.use((config) => {
    if (typeof window !== "undefined") {
        const token = localStorage.getItem("qe_token");
        if (token) config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
});

// ─── Types ──────────────────────────────────────────────────────────────
export interface ApiResponse<T> {
    data: T;
    meta: Record<string, unknown>;
    errors: { message: string }[];
}

export interface Stock {
    symbol: string;
    company_name: string;
    sector: string;
    nifty_weight: number;
    is_fo: boolean;
    is_active: boolean;
    added_date: string;
}

export interface Signal {
    id: number;
    symbol: string;
    company_name?: string;
    sector?: string;
    horizon: string;
    signal: number;
    confidence: number;
    current_price: number;
    target_price: number;
    stop_loss: number;
    regime: string;
    model_used: string;
    generated_at: string;
}

export interface Portfolio {
    id: string;
    name: string;
    base_currency: string;
    created_at: string;
    positions: Position[];
}

export interface Position {
    id: number;
    symbol: string;
    quantity: number;
    avg_price: number;
    updated_at: string;
}

export interface Trade {
    id: number;
    symbol: string;
    direction: "LONG" | "SHORT";
    entry_date: string;
    entry_price: number;
    quantity: number;
    exit_date?: string;
    exit_price?: number;
    stop_loss_entry?: number;
    target_entry?: number;
    horizon?: string;
    notes?: string;
    status: string;
    pnl_pct?: number;
    created_at?: string;
}

export interface CreateTradePayload {
    symbol: string;
    direction: "LONG" | "SHORT";
    entry_price: number;
    quantity: number;
    stop_loss_entry?: number;
    target_entry?: number;
    horizon?: string;
    notes?: string;
}

export interface BacktestRun {
    id: number;
    strategy?: string;
    status: string;
    created_at: string;
    config: Record<string, unknown>;
    result?: Record<string, unknown>;
    error?: Record<string, unknown>;
}

export interface RunBacktestPayload {
    strategy: string;
    start_date: string;
    end_date: string;
    symbols?: string[];
    params?: Record<string, unknown>;
    mode?: string;
}

export interface CalendarEvent {
    date: string;
    title: string;
    type: string;
    country?: string;
}

export interface MarketSnapshot {
    snapshot_time: string;
    nifty50?: number;
    nifty50_change_pct?: number;
    nifty_bank?: number;
    nifty_bank_change_pct?: number;
    nifty_it?: number;
    sensex?: number;
    vix?: number;
    nifty_breadth?: number;
    sector_breadth?: Record<string, number>;
    fii_dii_json?: Record<string, unknown>;
    extra?: Record<string, unknown>;
}

export interface AuthToken {
    access_token: string;
    token_type: string;
    user_id: number;
    username: string;
}

export interface LearnCurriculum {
    id: string;
    title: string;
    description: string;
    topics: string[];
    status: string;
    postmortem_count?: number;
}

export interface ReplaySession {
    id: number;
    created_at: string;
    status: string;
    strategy: string;
    start_date?: string;
    end_date?: string;
    symbols?: string[];
}

// ─── API Functions ───────────────────────────────────────────────────────

// Health
export const getHealth = () =>
    api.get<{ status: string; version: string }>("/v1/health").then((r) => r.data);

// Auth
export const register = (username: string, email: string, password: string) =>
    api.post<ApiResponse<AuthToken>>("/v1/auth/register", { username, email, password }).then((r) => r.data);

export const login = (username: string, password: string) =>
    api.post<ApiResponse<AuthToken>>("/v1/auth/login", { username, password }).then((r) => r.data);

// Stocks
export const listStocks = (page = 1, per_page = 50, sector?: string, search?: string) =>
    api.get<ApiResponse<Stock[]>>("/v1/stocks/", { params: { page, per_page, sector, search } }).then((r) => r.data);

export const getStock = (symbol: string) =>
    api.get<ApiResponse<Stock>>(`/v1/stocks/${symbol}`).then((r) => r.data);

// Signals
export interface SignalParams {
    horizon?: string;
    min_confidence?: number;
    sector?: string;
    signal_type?: string;
    page?: number;
    per_page?: number;
}

export const getRankedSignals = (params: SignalParams = {}) =>
    api.get<ApiResponse<Signal[]>>("/v1/signals/ranked", { params }).then((r) => r.data);

export const getTopBuys = (horizon = "10d", limit = 10) =>
    api.get<ApiResponse<Signal[]>>("/v1/signals/top-buys", { params: { horizon, limit } }).then((r) => r.data);

export const getTopSells = (horizon = "10d", limit = 10) =>
    api.get<ApiResponse<Signal[]>>("/v1/signals/top-sells", { params: { horizon, limit } }).then((r) => r.data);

// Portfolio
export const getPortfolio = () =>
    api.get<ApiResponse<Portfolio>>("/v1/portfolio/").then((r) => r.data);

// Trades
export const createTrade = (payload: CreateTradePayload) =>
    api.post<ApiResponse<Trade>>("/v1/trades/", payload).then((r) => r.data);

export const listTrades = (page = 1, per_page = 50, status?: string) =>
    api.get<ApiResponse<Trade[]>>("/v1/trades/", { params: { page, per_page, status } }).then((r) => r.data);

export const getTradePostmortem = (tradeId: number) =>
    api.get<ApiResponse<unknown>>(`/v1/trades/${tradeId}/postmortem`).then((r) => r.data);

// Backtest
export const runBacktest = (payload: RunBacktestPayload) =>
    api.post<ApiResponse<BacktestRun>>("/v1/backtest/run", payload).then((r) => r.data);

export const listBacktestRuns = (page = 1, per_page = 50) =>
    api.get<ApiResponse<BacktestRun[]>>("/v1/backtest/runs", { params: { page, per_page } }).then((r) => r.data);

export const getBacktestRun = (runId: number) =>
    api.get<ApiResponse<BacktestRun>>(`/v1/backtest/runs/${runId}`).then((r) => r.data);

// Paper Trading
export const getPaperStatus = () =>
    api.get<ApiResponse<{
        status: string; mode: string; open_trades: number;
        active_positions: number; engine: string; description: string;
    }>>("/v1/paper/").then((r) => r.data);

// Market
export const getMarketSnapshot = () =>
    api.get<ApiResponse<MarketSnapshot>>("/v1/market/").then((r) => r.data);

// Calendar
export const getCalendar = () =>
    api.get<ApiResponse<CalendarEvent[]>>("/v1/calendar/").then((r) => r.data);

// Learn
export const getLearnHome = () =>
    api.get<ApiResponse<{ status: string; curriculum: LearnCurriculum[]; postmortem_count: number }>>("/v1/learn/").then((r) => r.data);

// Replay
export const getReplayHome = () =>
    api.get<ApiResponse<{ status: string; sessions: ReplaySession[]; total_sessions: number; description: string }>>("/v1/replay/").then((r) => r.data);
