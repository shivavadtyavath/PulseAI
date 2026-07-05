/**
 * Status badge component.
 */
import React from "react";
import { clsx } from "clsx";

type BadgeVariant =
  | "buy"
  | "sell"
  | "hold"
  | "green"
  | "red"
  | "yellow"
  | "blue"
  | "purple"
  | "default"
  | "low"
  | "medium"
  | "high"
  | "critical"
  | "bullish"
  | "bearish"
  | "neutral";

interface BadgeProps {
  children: React.ReactNode;
  variant?: BadgeVariant;
  size?: "xs" | "sm" | "md";
  className?: string;
  pulse?: boolean;
}

const variantMap: Record<BadgeVariant, string> = {
  buy: "bg-pulse-green/15 text-pulse-green border border-pulse-green/30",
  sell: "bg-pulse-red/15 text-pulse-red border border-pulse-red/30",
  hold: "bg-yellow-400/15 text-yellow-400 border border-yellow-400/30",
  green: "bg-pulse-green/15 text-pulse-green border border-pulse-green/30",
  red: "bg-pulse-red/15 text-pulse-red border border-pulse-red/30",
  yellow: "bg-yellow-400/15 text-yellow-400 border border-yellow-400/30",
  blue: "bg-blue-500/15 text-blue-400 border border-blue-500/30",
  purple: "bg-purple-500/15 text-purple-400 border border-purple-500/30",
  default: "bg-bg-elevated text-text-secondary border border-bg-border",
  low: "bg-pulse-green/15 text-pulse-green border border-pulse-green/30",
  medium: "bg-yellow-400/15 text-yellow-400 border border-yellow-400/30",
  high: "bg-orange-400/15 text-orange-400 border border-orange-400/30",
  critical: "bg-pulse-red/15 text-pulse-red border border-pulse-red/30",
  bullish: "bg-pulse-green/15 text-pulse-green border border-pulse-green/30",
  bearish: "bg-pulse-red/15 text-pulse-red border border-pulse-red/30",
  neutral: "bg-bg-elevated text-text-secondary border border-bg-border",
};

const sizeMap = {
  xs: "text-[10px] px-1.5 py-0.5 rounded",
  sm: "text-xs px-2 py-0.5 rounded-md",
  md: "text-sm px-3 py-1 rounded-md",
};

export function Badge({
  children,
  variant = "default",
  size = "sm",
  className,
  pulse = false,
}: BadgeProps) {
  return (
    <span
      className={clsx(
        "inline-flex items-center gap-1 font-mono font-medium uppercase tracking-wide",
        variantMap[variant],
        sizeMap[size],
        pulse && "animate-pulse",
        className
      )}
    >
      {children}
    </span>
  );
}
