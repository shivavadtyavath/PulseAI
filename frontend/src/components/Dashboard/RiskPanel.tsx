"use client";
/**
 * RiskPanel — shows risk analysis from the analysis pipeline.
 * Uses our free risk_agent (scipy + yfinance).
 */
import { useMarketStore } from "@/store/marketStore";
import { AlertTriangle } from "lucide-react";
import { clsx } from "clsx";

export function RiskPanel({ className }: { className?: string }) {
  const { analyses, selectedSymbol } = useMarketStore();
  const analysis = analyses[selectedSymbol];
  const text = analysis?.text;

  return (
    <div className={clsx("p-4 space-y-3", className)}>
      <span className="text-xs font-semibold text-[var(--muted)] uppercase tracking-widest block">
        Risk Factors — {selectedSymbol}
      </span>
      {text?.key_risks && text.key_risks.length > 0 ? (
        <ul className="space-y-2">
          {text.key_risks.map((r, i) => (
            <li key={i} className="flex items-start gap-2 text-xs text-[var(--muted)]">
              <AlertTriangle size={11} className="text-[var(--red)] mt-0.5 shrink-0" />
              {r}
            </li>
          ))}
        </ul>
      ) : (
        <p className="text-xs text-[var(--muted)]">Run analysis to see risk factors.</p>
      )}
    </div>
  );
}

export default RiskPanel;
