"use client";
import { useEffect } from "react";
import { useMarketStore } from "@/store/marketStore";
import { getPipelineStatus } from "@/lib/api";

/**
 * Polls pipeline status every 10s while an analysis is running.
 */
export function useAgentStatus() {
  const { agentRunning, setPipelineStatus } = useMarketStore();

  useEffect(() => {
    if (!agentRunning) return;

    const timer = setInterval(async () => {
      try {
        const status = await getPipelineStatus();
        setPipelineStatus(status);
        if (status.status !== "running") clearInterval(timer);
      } catch {
        // ignore
      }
    }, 10000);

    return () => clearInterval(timer);
  }, [agentRunning, setPipelineStatus]);
}
