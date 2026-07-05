"use client";
/**
 * CandlestickChart — lightweight wrapper that renders the base64 chart from backend.
 * The actual candlestick rendering is done by mplfinance on the backend (free).
 */
import { useMarketStore } from "@/store/marketStore";

export function CandlestickChart() {
  const { chartBase64, selectedSymbol } = useMarketStore();
  if (!chartBase64) return null;
  return (
    <img
      src={`data:image/png;base64,${chartBase64}`}
      alt={`${selectedSymbol} candlestick chart`}
      className="w-full h-full object-contain"
    />
  );
}

export default CandlestickChart;
