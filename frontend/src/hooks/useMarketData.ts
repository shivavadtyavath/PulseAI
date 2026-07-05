"use client";
import { useEffect, useRef } from "react";
import { useMarketStore } from "@/store/marketStore";
import { getAllSnapshots, getWatchlist } from "@/lib/api";

/**
 * Polls the backend for market snapshots every 30s as a fallback
 * when WebSocket is not connected.
 */
export function useMarketData(pollInterval = 30000) {
  const { wsConnected, setSymbols, setWatchlist } = useMarketStore();
  const timerRef = useRef<NodeJS.Timeout | null>(null);

  async function fetchData() {
    try {
      const { snapshots, watchlist } = await getAllSnapshots();
      setSymbols(snapshots);
      setWatchlist(watchlist);
    } catch {
      // silently ignore — WS may already be providing data
    }
  }

  useEffect(() => {
    // Always fetch once on mount
    fetchData();

    // Poll only when WS is disconnected
    if (!wsConnected) {
      timerRef.current = setInterval(fetchData, pollInterval);
    }

    return () => {
      if (timerRef.current) clearInterval(timerRef.current);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [wsConnected]);
}
