"use client";
import { useEffect, useState } from "react";
import { useMarketStore } from "@/store/marketStore";
import { getChart } from "@/lib/api";
import { RefreshCw, BarChart2 } from "lucide-react";
import { clsx } from "clsx";

const PERIODS = ["1mo", "3mo", "6mo", "1y"];
const INTERVALS: Record<string, string> = {
  "1mo": "1d",
  "3mo": "1d",
  "6mo": "1wk",
  "1y": "1wk",
};

export default function ChartPanel() {
  const { selectedSymbol, chartBase64, chartIndicators, chartLoading, setChart, setChartLoading } =
    useMarketStore();
  const [period, setPeriod] = useState("3mo");
  const [error, setError] = useState<string | null>(null);

  async function loadChart(sym: string, per: string) {
    setChartLoading(true);
    setError(null);
    try {
      const data = await getChart(sym, per, INTERVALS[per] || "1d");
      setChart(data.chart_base64, data.indicators as Record<string, number>);
    } catch (e) {
      setError("Failed to load chart. Market may be closed.");
      setChartLoading(false);
    }
  }

  useEffect(() => {
    loadChart(selectedSymbol, period);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedSymbol, period]);

  const rsi = chartIndicators?.rsi;
  const rsiColor =
    rsi !== undefined
      ? rsi > 70
        ? "text-[var(--red)]"
        : rsi < 30
        ? "text-[var(--green)]"
        : "text-[var(--orange)]"
      : "text-[var(--muted)]";

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-3 border-b border-[var(--border)]">
        <div className="flex items-center gap-2">
          <BarChart2 size={16} className="text-[var(--blue)]" />
          <span className="text-sm font-semibold text-[var(--white)]">
            {selectedSymbol}
          </span>
          <span className="text-xs text-[var(--muted)]">Candlestick + Indicators</span>
        </div>

        <div className="flex items-center gap-2">
          {/* Period selector */}
          <div className="flex gap-1">
            {PERIODS.map((p) => (
              <button
                key={p}
                onClick={() => setPeriod(p)}
                className={clsx(
                  "px-2 py-1 rounded text-xs font-medium transition-colors",
                  period === p
                    ? "bg-[var(--blue)] text-white"
                    : "text-[var(--muted)] hover:text-[var(--white)] hover:bg-[var(--border)]"
                )}
              >
                {p}
              </button>
            ))}
          </div>

          {/* Refresh */}
          <button
            onClick={() => loadChart(selectedSymbol, period)}
            disabled={chartLoading}
            className="p-1.5 rounded hover:bg-[var(--border)] transition-colors disabled:opacity-50"
          >
            <RefreshCw
              size={13}
              className={clsx("text-[var(--muted)]", chartLoading && "animate-spin")}
            />
          </button>
        </div>
      </div>

      {/* Chart */}
      <div className="flex-1 relative overflow-hidden bg-[#0d1117]">
        {chartLoading && (
          <div className="absolute inset-0 flex items-center justify-center bg-[#0d1117]/80 z-10">
            <div className="flex flex-col items-center gap-3">
              <div className="w-8 h-8 border-2 border-[var(--blue)] border-t-transparent rounded-full animate-spin" />
              <span className="text-xs text-[var(--muted)]">Generating chart...</span>
            </div>
          </div>
        )}

        {error && !chartLoading && (
          <div className="absolute inset-0 flex items-center justify-center">
            <p className="text-[var(--muted)] text-sm">{error}</p>
          </div>
        )}

        {chartBase64 && !error && (
          <img
            src={`data:image/png;base64,${chartBase64}`}
            alt={`${selectedSymbol} candlestick chart`}
            className="w-full h-full object-contain"
          />
        )}

        {!chartBase64 && !chartLoading && !error && (
          <div className="absolute inset-0 flex items-center justify-center">
            <p className="text-[var(--muted)] text-sm">Select a symbol to view chart</p>
          </div>
        )}
      </div>

      {/* Indicators row */}
      {Object.keys(chartIndicators).length > 0 && (
        <div className="flex items-center gap-4 px-4 py-2 border-t border-[var(--border)] overflow-x-auto">
          {chartIndicators.rsi !== undefined && (
            <div className="flex items-center gap-1 shrink-0">
              <span className="text-[10px] text-[var(--muted)]">RSI</span>
              <span className={clsx("text-[10px] font-mono font-bold", rsiColor)}>
                {chartIndicators.rsi.toFixed(1)}
              </span>
            </div>
          )}
          {chartIndicators.macd !== undefined && (
            <div className="flex items-center gap-1 shrink-0">
              <span className="text-[10px] text-[var(--muted)]">MACD</span>
              <span className={clsx(
                "text-[10px] font-mono font-bold",
                chartIndicators.macd > 0 ? "text-[var(--green)]" : "text-[var(--red)]"
              )}>
                {chartIndicators.macd.toFixed(3)}
              </span>
            </div>
          )}
          {chartIndicators.bb_upper !== undefined && (
            <div className="flex items-center gap-1 shrink-0">
              <span className="text-[10px] text-[var(--muted)]">BB</span>
              <span className="text-[10px] font-mono text-[var(--blue)]">
                {chartIndicators.bb_lower?.toFixed(2)} – {chartIndicators.bb_upper?.toFixed(2)}
              </span>
            </div>
          )}
          {chartIndicators.price_change_30d !== undefined && (
            <div className="flex items-center gap-1 shrink-0">
              <span className="text-[10px] text-[var(--muted)]">30d</span>
              <span className={clsx(
                "text-[10px] font-mono font-bold",
                chartIndicators.price_change_30d >= 0 ? "text-[var(--green)]" : "text-[var(--red)]"
              )}>
                {chartIndicators.price_change_30d >= 0 ? "+" : ""}{chartIndicators.price_change_30d.toFixed(2)}%
              </span>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
