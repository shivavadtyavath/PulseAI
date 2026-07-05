import { create } from "zustand";
import type {
  AgentEvent,
  Briefing,
  ChartAnalysis,
  CombinedAnalysis,
  MarketSnapshot,
  PipelineStatus,
  RiskScore,
} from "@/lib/types";

interface MarketStore {
  // Market data
  symbols: Record<string, MarketSnapshot>;
  watchlist: string[];
  selectedSymbol: string;
  // alias used by old components
  marketData: Record<string, MarketSnapshot>;

  // Chart
  chartBase64: string | null;
  chartIndicators: Record<string, number>;
  chartLoading: boolean;
  chartAnalyses: Record<string, ChartAnalysis>;

  // Analysis
  analyses: Record<string, CombinedAnalysis>;
  riskScores: Record<string, RiskScore>;
  latestBriefing: Briefing | null;
  currentBriefing: Briefing | null;

  // Pipeline
  pipelineStatus: PipelineStatus;
  agentRunning: boolean;
  isAnalyzing: boolean;
  agentEvents: AgentEvent[];
  currentRun: string | null;

  // WebSocket
  wsConnected: boolean;

  // Actions
  setSymbols: (data: Record<string, MarketSnapshot>) => void;
  setWatchlist: (list: string[]) => void;
  selectSymbol: (symbol: string) => void;
  setSelectedSymbol: (symbol: string) => void;
  setChart: (base64: string, indicators: Record<string, number>) => void;
  setChartLoading: (loading: boolean) => void;
  setAnalyses: (analyses: CombinedAnalysis[]) => void;
  setBriefing: (briefing: Briefing) => void;
  setCurrentBriefing: (briefing: Briefing) => void;
  setPipelineStatus: (status: PipelineStatus) => void;
  setAgentRunning: (running: boolean) => void;
  setWsConnected: (connected: boolean) => void;
  updatePrice: (symbol: string, data: MarketSnapshot) => void;
  addAgentEvent: (event: AgentEvent) => void;
}

export const useMarketStore = create<MarketStore>((set) => ({
  symbols: {},
  watchlist: [],
  selectedSymbol: "AAPL",
  marketData: {},
  chartBase64: null,
  chartIndicators: {},
  chartLoading: false,
  chartAnalyses: {},
  analyses: {},
  riskScores: {},
  latestBriefing: null,
  currentBriefing: null,
  pipelineStatus: { status: "idle", last_run: null, duration_ms: null },
  agentRunning: false,
  isAnalyzing: false,
  agentEvents: [],
  currentRun: null,
  wsConnected: false,

  setSymbols: (data) => set({ symbols: data, marketData: data }),

  setWatchlist: (list) =>
    set((state) => ({
      watchlist: list,
      selectedSymbol: list[0] || state.selectedSymbol,
    })),

  selectSymbol: (symbol) => set({ selectedSymbol: symbol }),
  setSelectedSymbol: (symbol) => set({ selectedSymbol: symbol }),

  setChart: (base64, indicators) =>
    set({ chartBase64: base64, chartIndicators: indicators, chartLoading: false }),

  setChartLoading: (loading) => set({ chartLoading: loading }),

  setAnalyses: (analyses) =>
    set({
      analyses: Object.fromEntries(analyses.map((a) => [a.symbol, a])),
      isAnalyzing: false,
    }),

  setBriefing: (briefing) =>
    set({ latestBriefing: briefing, currentBriefing: briefing }),

  setCurrentBriefing: (briefing) =>
    set({ currentBriefing: briefing, latestBriefing: briefing }),

  setPipelineStatus: (status) =>
    set({
      pipelineStatus: status,
      isAnalyzing: status.status === "running",
    }),

  setAgentRunning: (running) =>
    set({ agentRunning: running, isAnalyzing: running }),

  setWsConnected: (connected) => set({ wsConnected: connected }),

  updatePrice: (symbol, data) =>
    set((state) => ({
      symbols: { ...state.symbols, [symbol]: data },
      marketData: { ...state.marketData, [symbol]: data },
    })),

  addAgentEvent: (event) =>
    set((state) => ({
      agentEvents: [event, ...state.agentEvents].slice(0, 100),
    })),
}));
