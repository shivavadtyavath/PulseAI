import axios from "axios";
import type {
  Briefing,
  ChartData,
  CombinedAnalysis,
  MarketSnapshot,
  PipelineStatus,
} from "./types";

const BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

const api = axios.create({
  baseURL: `${BASE}/api/v1`,
  timeout: 120000,
});

// ── Market ────────────────────────────────────────────────────────────────────

export async function getAllSnapshots(): Promise<{
  snapshots: Record<string, MarketSnapshot>;
  watchlist: string[];
}> {
  const { data } = await api.get("/market/snapshot");
  return data;
}

export async function getSnapshot(symbol: string): Promise<MarketSnapshot> {
  const { data } = await api.get(`/market/snapshot/${symbol}`);
  return data;
}

export async function getChart(
  symbol: string,
  period = "3mo",
  interval = "1d"
): Promise<ChartData> {
  const { data } = await api.get(`/market/chart/${symbol}`, {
    params: { period, interval },
  });
  return data;
}

export async function getWatchlist(): Promise<{ watchlist: string[] }> {
  const { data } = await api.get("/market/watchlist");
  return data;
}

export async function addToWatchlist(symbol: string): Promise<void> {
  await api.post(`/market/watchlist`, null, { params: { symbol } });
}

// ── Agents ────────────────────────────────────────────────────────────────────

export async function runAnalysis(symbols: string[]): Promise<{
  status: string;
  analyses: CombinedAnalysis[];
  pipeline_duration_ms: number;
}> {
  const { data } = await api.post("/agents/analyze", { symbols });
  return data;
}

export async function getPipelineStatus(): Promise<PipelineStatus> {
  const { data } = await api.get("/agents/status");
  return data;
}

export async function getLatestAnalysis(): Promise<{
  analyses: CombinedAnalysis[];
  briefing: Briefing;
}> {
  const { data } = await api.get("/agents/latest");
  return data;
}

export async function getAnalysisHistory(limit = 20): Promise<CombinedAnalysis[]> {
  const { data } = await api.get("/agents/history", { params: { limit } });
  return data;
}

// ── Briefing ──────────────────────────────────────────────────────────────────

export async function generateBriefing(symbols?: string[]): Promise<Briefing> {
  const { data } = await api.post("/briefing/generate", { symbols });
  return data;
}

export async function getLatestBriefing(): Promise<Briefing> {
  const { data } = await api.get("/briefing/latest");
  return data;
}

export function getAudioUrl(briefingId: number): string {
  return `${BASE}/api/v1/briefing/audio/${briefingId}`;
}

export async function getBriefingHistory(limit = 10): Promise<Briefing[]> {
  const { data } = await api.get("/briefing/history", { params: { limit } });
  return data;
}

// ── Briefing API object (used by BriefingPlayer component) ────────────────────

export const briefingApi = {
  generate: (symbols: string[]) =>
    api.post<Briefing>("/briefing/generate", { symbols }),
  getLatest: () => api.get<Briefing>("/briefing/latest"),
  getHistory: (limit = 10) =>
    api.get<Briefing[]>("/briefing/history", { params: { limit } }),
};

// ── Health ────────────────────────────────────────────────────────────────────

export async function getHealth(): Promise<Record<string, unknown>> {
  const { data } = await axios.get(`${BASE}/health`);
  return data;
}
