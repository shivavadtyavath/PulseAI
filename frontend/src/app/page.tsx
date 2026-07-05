"use client";
import { useEffect } from "react";
import { useMarketStore } from "@/store/marketStore";
import { useWebSocket } from "@/hooks/useWebSocket";
import { getAllSnapshots, getLatestBriefing } from "@/lib/api";
import WatchList from "@/components/WatchList";
import ChartPanel from "@/components/ChartPanel";
import AnalysisPanel from "@/components/AnalysisPanel";
import BriefingPanel from "@/components/BriefingPanel";
import AgentPipeline from "@/components/AgentPipeline";
import { Activity, Wifi, WifiOff, Zap } from "lucide-react";
import { clsx } from "clsx";

export default function Dashboard() {
  const { wsConnected, setSymbols, setWatchlist, setBriefing } = useMarketStore();

  // Connect WebSocket
  useWebSocket();

  // Initial data load
  useEffect(() => {
    getAllSnapshots()
      .then(({ snapshots, watchlist }) => {
        setSymbols(snapshots);
        setWatchlist(watchlist);
      })
      .catch(console.error);

    getLatestBriefing()
      .then(setBriefing)
      .catch(() => {}); // silently ignore if no briefing yet
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <div className="flex flex-col h-screen bg-[var(--bg)] overflow-hidden">
      {/* ── Top Header ──────────────────────────────────────────────────── */}
      <header className="flex items-center justify-between px-5 py-2.5 border-b border-[var(--border)] bg-[var(--surface)] shrink-0">
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-2">
            <div className="w-7 h-7 rounded-lg bg-gradient-to-br from-[var(--blue)] to-[var(--green)] flex items-center justify-center">
              <Activity size={14} className="text-black" />
            </div>
            <span className="text-base font-bold text-[var(--white)]">PulseAI</span>
          </div>
          <span className="text-xs text-[var(--muted)] hidden sm:block">
            Real-Time Multimodal Market Intelligence
          </span>
        </div>

        <div className="flex items-center gap-4">
          {/* Stack badges */}
          <div className="hidden md:flex items-center gap-1.5">
            {["Groq LLM", "LangGraph", "ChromaDB", "yfinance", "edge-tts"].map((t) => (
              <span
                key={t}
                className="text-[10px] px-2 py-0.5 rounded bg-[var(--border)] text-[var(--muted)]"
              >
                {t}
              </span>
            ))}
          </div>

          {/* WS status */}
          <div className={clsx(
            "flex items-center gap-1.5 text-xs px-2.5 py-1 rounded-full border",
            wsConnected
              ? "text-[var(--green)] border-green-900/40 bg-green-900/10"
              : "text-[var(--red)] border-red-900/40 bg-red-900/10"
          )}>
            {wsConnected
              ? <Wifi size={11} />
              : <WifiOff size={11} />}
            <span>{wsConnected ? "Live" : "Offline"}</span>
          </div>

          {/* Free stack badge */}
          <div className="flex items-center gap-1.5 text-xs px-2.5 py-1 rounded-full border border-[var(--orange)]/30 bg-orange-900/10 text-[var(--orange)]">
            <Zap size={11} />
            <span>100% Free</span>
          </div>
        </div>
      </header>

      {/* ── Main Layout ─────────────────────────────────────────────────── */}
      {/*
        Layout (left→right):
        [Watchlist 200px] | [Chart flex] | [Right panel 280px]
        Right panel (top→bottom):
          [Agent Pipeline] | [Analysis] | [Briefing]
      */}
      <main className="flex flex-1 min-h-0 overflow-hidden">

        {/* Left: Watchlist */}
        <aside className="w-48 shrink-0 border-r border-[var(--border)] bg-[var(--surface)] overflow-hidden flex flex-col">
          <WatchList />
        </aside>

        {/* Center: Chart */}
        <section className="flex-1 min-w-0 border-r border-[var(--border)] flex flex-col overflow-hidden">
          <ChartPanel />
        </section>

        {/* Right: Agent Pipeline + Analysis + Briefing */}
        <aside className="w-72 shrink-0 flex flex-col overflow-hidden bg-[var(--surface)]">
          {/* Agent Pipeline */}
          <div className="border-b border-[var(--border)] shrink-0" style={{ maxHeight: "260px", overflowY: "auto" }}>
            <AgentPipeline />
          </div>

          {/* Analysis */}
          <div className="flex-1 border-b border-[var(--border)] overflow-hidden flex flex-col min-h-0">
            <AnalysisPanel />
          </div>

          {/* Briefing */}
          <div className="shrink-0" style={{ height: "220px", overflowY: "auto" }}>
            <BriefingPanel />
          </div>
        </aside>
      </main>
    </div>
  );
}
