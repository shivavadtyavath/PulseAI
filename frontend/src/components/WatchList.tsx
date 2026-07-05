"use client";
import { useMarketStore } from "@/store/marketStore";
import { TrendingUp, TrendingDown, Minus } from "lucide-react";
import { clsx } from "clsx";

function formatPrice(price: number): string {
  if (price >= 1000) return price.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  if (price >= 1) return price.toFixed(2);
  return price.toFixed(4);
}

function formatVolume(vol: number | null): string {
  if (!vol) return "—";
  if (vol >= 1e9) return `${(vol / 1e9).toFixed(1)}B`;
  if (vol >= 1e6) return `${(vol / 1e6).toFixed(1)}M`;
  if (vol >= 1e3) return `${(vol / 1e3).toFixed(0)}K`;
  return vol.toFixed(0);
}

export default function WatchList() {
  const { symbols, watchlist, selectedSymbol, selectSymbol } = useMarketStore();

  return (
    <div className="flex flex-col h-full">
      <div className="px-4 py-3 border-b border-[var(--border)]">
        <h2 className="text-xs font-semibold text-[var(--muted)] uppercase tracking-widest">
          Watchlist
        </h2>
      </div>

      <div className="flex-1 overflow-y-auto">
        {watchlist.length === 0 ? (
          <div className="p-4 text-[var(--muted)] text-sm text-center mt-8">
            Fetching market data...
          </div>
        ) : (
          watchlist.map((symbol) => {
            const snap = symbols[symbol];
            const isSelected = symbol === selectedSymbol;
            const change = snap?.change_pct ?? null;
            const isUp = change !== null && change > 0;
            const isDown = change !== null && change < 0;

            return (
              <button
                key={symbol}
                onClick={() => selectSymbol(symbol)}
                className={clsx(
                  "w-full px-4 py-3 border-b border-[var(--border)] text-left transition-all duration-150",
                  "hover:bg-[var(--surface-2)] focus:outline-none",
                  isSelected && "bg-[var(--surface-2)] border-l-2 border-l-[var(--blue)]"
                )}
              >
                <div className="flex items-center justify-between">
                  {/* Symbol + trend icon */}
                  <div className="flex items-center gap-2">
                    <span className={clsx(
                      "text-sm font-bold",
                      isSelected ? "text-[var(--blue)]" : "text-[var(--white)]"
                    )}>
                      {symbol}
                    </span>
                    {isUp && <TrendingUp size={12} className="text-[var(--green)]" />}
                    {isDown && <TrendingDown size={12} className="text-[var(--red)]" />}
                    {!isUp && !isDown && <Minus size={12} className="text-[var(--muted)]" />}
                  </div>

                  {/* Price */}
                  <span className="text-sm font-mono font-semibold text-[var(--white)]">
                    {snap ? `$${formatPrice(snap.price)}` : "—"}
                  </span>
                </div>

                <div className="flex items-center justify-between mt-1">
                  {/* Volume */}
                  <span className="text-xs text-[var(--muted)]">
                    Vol {formatVolume(snap?.volume ?? null)}
                  </span>

                  {/* Change % */}
                  <span className={clsx(
                    "text-xs font-semibold px-1.5 py-0.5 rounded",
                    isUp && "text-[var(--green)] bg-green-900/20",
                    isDown && "text-[var(--red)] bg-red-900/20",
                    !isUp && !isDown && "text-[var(--muted)]"
                  )}>
                    {change !== null
                      ? `${change >= 0 ? "+" : ""}${change.toFixed(2)}%`
                      : "—"}
                  </span>
                </div>

                {/* High / Low */}
                {snap?.high && snap?.low && (
                  <div className="flex gap-3 mt-1">
                    <span className="text-[10px] text-[var(--muted)]">
                      H: <span className="text-[var(--green)]">{formatPrice(snap.high)}</span>
                    </span>
                    <span className="text-[10px] text-[var(--muted)]">
                      L: <span className="text-[var(--red)]">{formatPrice(snap.low)}</span>
                    </span>
                  </div>
                )}
              </button>
            );
          })
        )}
      </div>
    </div>
  );
}
