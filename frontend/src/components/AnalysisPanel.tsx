"use client";
import { useMarketStore } from "@/store/marketStore";
import { TrendingUp, TrendingDown, Minus, ShieldAlert, Zap, Eye, FileText } from "lucide-react";
import { clsx } from "clsx";

function SignalBadge({ signal }: { signal: string }) {
  const map: Record<string, { label: string; color: string; bg: string }> = {
    buy: { label: "BUY", color: "text-[var(--green)]", bg: "bg-green-900/30" },
    sell: { label: "SELL", color: "text-[var(--red)]", bg: "bg-red-900/30" },
    hold: { label: "HOLD", color: "text-[var(--orange)]", bg: "bg-orange-900/30" },
  };
  const s = map[signal?.toLowerCase()] || map.hold;
  return (
    <span className={clsx("px-3 py-1 rounded-full text-sm font-bold tracking-wider", s.color, s.bg)}>
      {s.label}
    </span>
  );
}

function TrendIcon({ trend }: { trend: string }) {
  if (trend === "bullish") return <TrendingUp size={16} className="text-[var(--green)]" />;
  if (trend === "bearish") return <TrendingDown size={16} className="text-[var(--red)]" />;
  return <Minus size={16} className="text-[var(--muted)]" />;
}

function ConfidenceBar({ value }: { value: number }) {
  const pct = Math.round(value * 100);
  const color = pct >= 70 ? "bg-[var(--green)]" : pct >= 50 ? "bg-[var(--orange)]" : "bg-[var(--red)]";
  return (
    <div className="flex items-center gap-2">
      <div className="flex-1 h-1.5 bg-[var(--border)] rounded-full overflow-hidden">
        <div className={clsx("h-full rounded-full transition-all", color)} style={{ width: `${pct}%` }} />
      </div>
      <span className="text-xs text-[var(--muted)] w-8 text-right">{pct}%</span>
    </div>
  );
}

export default function AnalysisPanel() {
  const { selectedSymbol, analyses } = useMarketStore();
  const analysis = analyses[selectedSymbol];

  if (!analysis) {
    return (
      <div className="flex flex-col h-full">
        <div className="px-4 py-3 border-b border-[var(--border)]">
          <h2 className="text-xs font-semibold text-[var(--muted)] uppercase tracking-widest">AI Analysis</h2>
        </div>
        <div className="flex-1 flex items-center justify-center">
          <div className="text-center px-6">
            <Zap size={32} className="text-[var(--border)] mx-auto mb-3" />
            <p className="text-[var(--muted)] text-sm">
              Click <span className="text-[var(--blue)]">Run Analysis</span> to generate AI insights
            </p>
          </div>
        </div>
      </div>
    );
  }

  const { vision, text, final_signal, final_confidence, summary } = analysis;

  return (
    <div className="flex flex-col h-full overflow-y-auto">
      <div className="px-4 py-3 border-b border-[var(--border)] flex items-center justify-between">
        <h2 className="text-xs font-semibold text-[var(--muted)] uppercase tracking-widest">
          AI Analysis — {selectedSymbol}
        </h2>
        <SignalBadge signal={final_signal} />
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-4">

        {/* Confidence */}
        <div className="space-y-1">
          <div className="flex items-center justify-between">
            <span className="text-xs text-[var(--muted)]">Overall Confidence</span>
          </div>
          <ConfidenceBar value={final_confidence} />
        </div>

        {/* Summary */}
        {summary && (
          <div className="bg-[var(--surface-2)] rounded-lg p-3 border border-[var(--border)]">
            <p className="text-xs text-[var(--white)] leading-relaxed">{summary}</p>
          </div>
        )}

        {/* Vision analysis */}
        {vision && (
          <div className="space-y-2">
            <div className="flex items-center gap-2">
              <Eye size={12} className="text-[var(--blue)]" />
              <span className="text-xs font-semibold text-[var(--muted)] uppercase tracking-wider">Chart Analysis</span>
            </div>
            <div className="bg-[var(--surface-2)] rounded-lg p-3 border border-[var(--border)] space-y-2">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <TrendIcon trend={vision.trend} />
                  <span className={clsx(
                    "text-sm font-semibold capitalize",
                    vision.trend === "bullish" ? "text-[var(--green)]" :
                    vision.trend === "bearish" ? "text-[var(--red)]" : "text-[var(--muted)]"
                  )}>{vision.trend}</span>
                </div>
                {vision.pattern && (
                  <span className="text-xs text-[var(--orange)] bg-orange-900/20 px-2 py-0.5 rounded">
                    {vision.pattern}
                  </span>
                )}
              </div>

              {(vision.support_level || vision.resistance_level) && (
                <div className="flex gap-4">
                  {vision.support_level && (
                    <div>
                      <span className="text-[10px] text-[var(--muted)]">Support </span>
                      <span className="text-xs font-mono text-[var(--green)]">${vision.support_level.toFixed(2)}</span>
                    </div>
                  )}
                  {vision.resistance_level && (
                    <div>
                      <span className="text-[10px] text-[var(--muted)]">Resistance </span>
                      <span className="text-xs font-mono text-[var(--red)]">${vision.resistance_level.toFixed(2)}</span>
                    </div>
                  )}
                </div>
              )}

              {vision.reasoning && (
                <p className="text-xs text-[var(--muted)] leading-relaxed">{vision.reasoning}</p>
              )}
            </div>
          </div>
        )}

        {/* Text / News analysis */}
        {text && (
          <div className="space-y-2">
            <div className="flex items-center gap-2">
              <FileText size={12} className="text-[var(--orange)]" />
              <span className="text-xs font-semibold text-[var(--muted)] uppercase tracking-wider">News Sentiment</span>
            </div>
            <div className="bg-[var(--surface-2)] rounded-lg p-3 border border-[var(--border)] space-y-3">
              {/* Sentiment */}
              <div className="flex items-center gap-2">
                <span className={clsx(
                  "text-xs font-semibold capitalize px-2 py-0.5 rounded",
                  text.overall_sentiment === "bullish" ? "text-[var(--green)] bg-green-900/20" :
                  text.overall_sentiment === "bearish" ? "text-[var(--red)] bg-red-900/20" :
                  "text-[var(--muted)] bg-[var(--border)]"
                )}>{text.overall_sentiment}</span>
                <span className="text-xs text-[var(--muted)]">{text.price_outlook}</span>
              </div>

              {text.news_summary && (
                <p className="text-xs text-[var(--muted)] leading-relaxed">{text.news_summary}</p>
              )}

              {/* Risks */}
              {text.key_risks?.length > 0 && (
                <div>
                  <div className="flex items-center gap-1 mb-1">
                    <ShieldAlert size={10} className="text-[var(--red)]" />
                    <span className="text-[10px] text-[var(--red)]">Risks</span>
                  </div>
                  <ul className="space-y-0.5">
                    {text.key_risks.slice(0, 3).map((r, i) => (
                      <li key={i} className="text-xs text-[var(--muted)] flex gap-1">
                        <span className="text-[var(--red)]">•</span> {r}
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {/* Opportunities */}
              {text.opportunities?.length > 0 && (
                <div>
                  <div className="flex items-center gap-1 mb-1">
                    <Zap size={10} className="text-[var(--green)]" />
                    <span className="text-[10px] text-[var(--green)]">Opportunities</span>
                  </div>
                  <ul className="space-y-0.5">
                    {text.opportunities.slice(0, 3).map((o, i) => (
                      <li key={i} className="text-xs text-[var(--muted)] flex gap-1">
                        <span className="text-[var(--green)]">•</span> {o}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
