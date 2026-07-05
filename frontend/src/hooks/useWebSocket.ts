"use client";
import { useEffect, useRef, useCallback } from "react";
import { useMarketStore } from "@/store/marketStore";
import type { MarketSnapshot, WSMessage } from "@/lib/types";

const WS_URL = process.env.NEXT_PUBLIC_WS_URL || "ws://localhost:8000";
const RECONNECT_DELAY = 3000;
const PING_INTERVAL = 25000;

export function useWebSocket() {
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimerRef = useRef<NodeJS.Timeout | null>(null);
  const pingTimerRef = useRef<NodeJS.Timeout | null>(null);
  const mountedRef = useRef(true);

  const { setSymbols, setWsConnected, setAnalyses, setBriefing } =
    useMarketStore();

  const connect = useCallback(() => {
    if (!mountedRef.current) return;
    if (wsRef.current?.readyState === WebSocket.OPEN) return;

    try {
      const ws = new WebSocket(`${WS_URL}/ws`);
      wsRef.current = ws;

      ws.onopen = () => {
        if (!mountedRef.current) return;
        setWsConnected(true);

        // Heartbeat ping
        pingTimerRef.current = setInterval(() => {
          if (ws.readyState === WebSocket.OPEN) {
            ws.send("ping");
          }
        }, PING_INTERVAL);
      };

      ws.onmessage = (event) => {
        if (!mountedRef.current) return;
        try {
          const msg: WSMessage = JSON.parse(event.data);

          if (msg.type === "price_update") {
            const snapshots = msg.data as Record<string, MarketSnapshot>;
            setSymbols(snapshots);
          } else if (msg.type === "analysis_complete") {
            const analyses = msg.data.analyses as Parameters<typeof setAnalyses>[0];
            if (analyses) setAnalyses(analyses);
          } else if (msg.type === "briefing_ready") {
            const briefing = msg.data.briefing as Parameters<typeof setBriefing>[0];
            if (briefing) setBriefing(briefing);
          }
        } catch {
          // ignore parse errors
        }
      };

      ws.onerror = () => {
        setWsConnected(false);
      };

      ws.onclose = () => {
        if (!mountedRef.current) return;
        setWsConnected(false);
        if (pingTimerRef.current) clearInterval(pingTimerRef.current);
        // Auto-reconnect
        reconnectTimerRef.current = setTimeout(connect, RECONNECT_DELAY);
      };
    } catch {
      reconnectTimerRef.current = setTimeout(connect, RECONNECT_DELAY);
    }
  }, [setSymbols, setWsConnected, setAnalyses, setBriefing]);

  useEffect(() => {
    mountedRef.current = true;
    connect();

    return () => {
      mountedRef.current = false;
      if (reconnectTimerRef.current) clearTimeout(reconnectTimerRef.current);
      if (pingTimerRef.current) clearInterval(pingTimerRef.current);
      wsRef.current?.close();
    };
  }, [connect]);
}
