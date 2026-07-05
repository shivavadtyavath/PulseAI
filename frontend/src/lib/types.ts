// ── Core market types ─────────────────────────────────────────────────────────

export interface MarketSnapshot {
  symbol: string;
  price: number;
  open_price: number | null;
  high: number | null;
  low: number | null;
  volume: number | null;
  change_pct: number | null;
  market_cap: number | null;
  timestamp: string | null;
}

// Alias used by old pre-built components
export type MarketData = MarketSnapshot & {
  name?: string;
  open?: number;
  close?: number;
  change?: number;
  pe_ratio?: number | null;
  fifty_two_week_high?: number | null;
  fifty_two_week_low?: number | null;
  indicators?: TechnicalIndicators;
};

export interface TechnicalIndicators {
  rsi?: number | null;
  macd?: number | null;
  macd_signal?: number | null;
  macd_histogram?: number | null;
  bb_upper?: number | null;
  bb_middle?: number | null;
  bb_lower?: number | null;
  sma_20?: number | null;
  sma_50?: number | null;
  ema_12?: number | null;
  ema_26?: number | null;
  atr?: number | null;
  volume_sma?: number | null;
}

// ── Analysis types ────────────────────────────────────────────────────────────

export type Signal = "buy" | "sell" | "hold";
export type TrendDirection = "uptrend" | "downtrend" | "sideways";
export type TrendStrength = "strong" | "moderate" | "weak";
export type RiskLevel = "low" | "medium" | "high" | "critical";

export interface ChartPattern {
  name: string;
  confidence: number;
  description: string;
}

export interface ChartAnalysis {
  symbol: string;
  trend_direction: TrendDirection;
  trend_strength: TrendStrength;
  signal: Signal;
  signal_confidence: number;
  patterns: ChartPattern[];
  key_observations: string[];
  volume_analysis?: string;
  chart_image_b64?: string;
}

export interface VisionAnalysis {
  symbol: string;
  trend: "bullish" | "bearish" | "neutral";
  pattern: string | null;
  support_level: number | null;
  resistance_level: number | null;
  signal: Signal;
  confidence: number;
  reasoning: string;
}

export interface TextAnalysis {
  symbol: string;
  overall_sentiment: "bullish" | "bearish" | "neutral";
  key_risks: string[];
  opportunities: string[];
  price_outlook: string;
  confidence: number;
  news_summary: string;
}

export interface CombinedAnalysis {
  symbol: string;
  vision: VisionAnalysis | null;
  text: TextAnalysis | null;
  final_signal: Signal;
  final_confidence: number;
  summary: string;
  created_at: string | null;
}

export interface RiskScore {
  symbol: string;
  score: number;
  level: RiskLevel;
  var_95: number;
  var_99: number;
  sharpe_ratio: number | null;
  max_drawdown: number;
  volatility_annualized: number;
  beta: number | null;
  risk_factors: string[];
  explanation?: string;
}

// ── Briefing types ────────────────────────────────────────────────────────────

export interface Briefing {
  id: number | null;
  title: string;
  symbols: string;
  script: string;
  audio_available: boolean;
  audio_url: string | null;
  duration_seconds: number | null;
  created_at: string | null;
  // extended fields used by old BriefingPlayer component
  transcript?: string;
  audio_duration_seconds?: number;
  market_summary?: string;
}

// ── Chart data ────────────────────────────────────────────────────────────────

export interface ChartData {
  symbol: string;
  period: string;
  interval: string;
  chart_base64: string;
  indicators: Record<string, number>;
}

// ── Pipeline / agent types ────────────────────────────────────────────────────

export interface PipelineStatus {
  status: "idle" | "running" | "done" | "partial" | "error";
  last_run: string | null;
  duration_ms: number | null;
}

export type AgentStep = "research" | "vision" | "analysis" | "briefing";

export interface AgentEvent {
  run_id: string;
  agent_name: string;
  event_type: "started" | "completed" | "failed" | "info";
  message: string;
  timestamp: string;
}

// ── WebSocket ─────────────────────────────────────────────────────────────────

export interface WSMessage {
  type: "price_update" | "analysis_complete" | "briefing_ready" | "pong" | "error";
  data: Record<string, unknown>;
  timestamp: string;
}
