"use client";
import { useState } from "react";
import { useMarketStore } from "@/store/marketStore";
import { runAnalysis } from "@/lib/api";
import { Loader2, CheckCircle2, Circle, ArrowRight, Play } from "lucide-react";
import { clsx } from "clsx";

type StepStatus = "idle" | "running" | "done" | "error";

interface Step {
  id: string;
  label: string;
  description: string;
}

const STEPS: Step[] = [
  { id: "research", label: "Research Agent", description: "Fetching news + RAG context" },
  { id: "vision", label: "Vision Agent", description: "Analyzing charts with AI" },
  { id: "analysis", label: "Analysis Agent", description: "Synthesizing signals" },
  { id: "briefing", label: "Briefing Agent", description: "Generating voice briefing" },
];

export default function AgentPipeline() {
  const { watchlist, setAnalyses, setBriefing, agentRunning, setAgentRunning, setPipelineStatus } =
    useMarketStore();

  const [stepStatuses, setStepStatuses] = useState<Record<string, StepStatus>>({
    research: "idle",
    vision: "idle",
    analysis: "idle",
    briefing: "idle",
  });
  const [error, setError] = useState<string | null>(null);
  const [durationMs, setDurationMs] = useState<number | null>(null);

  function setStep(id: string, status: StepStatus) {
    setStepStatuses((prev) => ({ ...prev, [id]: status }));
  }

  async function runPipeline() {
    if (agentRunning) return;
    setAgentRunning(true);
    setError(null);
    setDurationMs(null);
    STEPS.forEach((s) => setStep(s.id, "idle"));

    const symbols = watchlist.slice(0, 5);

    try {
      // Simulate sequential progress (the backend runs all at once)
      setStep("research", "running");
      const result = await runAnalysis(symbols);
      setStep("research", "done");
      setStep("vision", "done");
      setStep("analysis", "done");
      setStep("briefing", "done");

      setAnalyses(result.analyses);
      setDurationMs(result.pipeline_duration_ms);
      setPipelineStatus({
        status: result.status as "done" | "partial",
        last_run: new Date().toISOString(),
        duration_ms: result.pipeline_duration_ms,
      });
    } catch (e) {
      setError("Pipeline failed. Check backend connection.");
      STEPS.forEach((s) => {
        if (stepStatuses[s.id] === "running") setStep(s.id, "error");
      });
      setPipelineStatus({ status: "error", last_run: null, duration_ms: null });
    } finally {
      setAgentRunning(false);
    }
  }

  return (
    <div className="flex flex-col h-full">
      <div className="px-4 py-3 border-b border-[var(--border)] flex items-center justify-between">
        <h2 className="text-xs font-semibold text-[var(--muted)] uppercase tracking-widest">
          Agent Pipeline
        </h2>
        <button
          onClick={runPipeline}
          disabled={agentRunning}
          className={clsx(
            "flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs font-semibold transition-all",
            agentRunning
              ? "bg-[var(--border)] text-[var(--muted)] cursor-not-allowed"
              : "bg-[var(--blue)] text-white hover:brightness-110"
          )}
        >
          {agentRunning ? (
            <Loader2 size={11} className="animate-spin" />
          ) : (
            <Play size={11} />
          )}
          {agentRunning ? "Running..." : "Run Analysis"}
        </button>
      </div>

      <div className="p-4 space-y-3">
        {STEPS.map((step, idx) => {
          const status = stepStatuses[step.id];
          return (
            <div key={step.id} className="flex items-start gap-3">
              {/* Status icon */}
              <div className="flex flex-col items-center">
                <div className={clsx(
                  "w-6 h-6 rounded-full flex items-center justify-center shrink-0 transition-all",
                  status === "done" && "text-[var(--green)]",
                  status === "running" && "text-[var(--blue)]",
                  status === "error" && "text-[var(--red)]",
                  status === "idle" && "text-[var(--border)]"
                )}>
                  {status === "done" && <CheckCircle2 size={18} />}
                  {status === "running" && <Loader2 size={18} className="animate-spin" />}
                  {status === "error" && <Circle size={18} className="text-[var(--red)]" />}
                  {status === "idle" && <Circle size={18} />}
                </div>
                {idx < STEPS.length - 1 && (
                  <div className={clsx(
                    "w-px h-6 mt-1 transition-colors",
                    status === "done" ? "bg-[var(--green)]" : "bg-[var(--border)]"
                  )} />
                )}
              </div>

              {/* Step info */}
              <div className="flex-1 pb-2">
                <p className={clsx(
                  "text-sm font-medium transition-colors",
                  status === "done" ? "text-[var(--white)]" :
                  status === "running" ? "text-[var(--blue)]" :
                  "text-[var(--muted)]"
                )}>{step.label}</p>
                <p className="text-xs text-[var(--muted)] mt-0.5">{step.description}</p>
              </div>
            </div>
          );
        })}

        {/* Duration */}
        {durationMs !== null && (
          <div className="pt-2 border-t border-[var(--border)]">
            <p className="text-xs text-[var(--muted)]">
              Completed in{" "}
              <span className="text-[var(--green)] font-mono">{(durationMs / 1000).toFixed(1)}s</span>
            </p>
          </div>
        )}

        {/* Error */}
        {error && (
          <p className="text-xs text-[var(--red)] bg-red-900/20 rounded px-3 py-2">{error}</p>
        )}

        {/* Symbols */}
        {watchlist.length > 0 && (
          <div className="pt-2">
            <p className="text-[10px] text-[var(--muted)] mb-1.5">Analyzing:</p>
            <div className="flex flex-wrap gap-1">
              {watchlist.slice(0, 5).map((s) => (
                <span key={s} className="text-[10px] px-2 py-0.5 bg-[var(--border)] text-[var(--muted)] rounded">
                  {s}
                </span>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
