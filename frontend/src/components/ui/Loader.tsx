/**
 * Loading spinner and skeleton components.
 */
import React from "react";
import { clsx } from "clsx";

interface LoaderProps {
  size?: "sm" | "md" | "lg";
  className?: string;
  label?: string;
}

const sizeMap = {
  sm: "h-4 w-4 border-2",
  md: "h-7 w-7 border-2",
  lg: "h-10 w-10 border-[3px]",
};

export function Loader({ size = "md", className, label }: LoaderProps) {
  return (
    <div className={clsx("flex flex-col items-center gap-2", className)}>
      <div
        className={clsx(
          "animate-spin rounded-full border-pulse-green/20 border-t-pulse-green",
          sizeMap[size]
        )}
        role="status"
        aria-label={label || "Loading"}
      />
      {label && <span className="text-xs text-text-muted">{label}</span>}
    </div>
  );
}

interface SkeletonProps {
  className?: string;
  lines?: number;
}

export function Skeleton({ className, lines = 1 }: SkeletonProps) {
  return (
    <div className="space-y-2">
      {Array.from({ length: lines }).map((_, i) => (
        <div
          key={i}
          className={clsx(
            "animate-pulse rounded bg-bg-elevated",
            i === lines - 1 && lines > 1 ? "w-3/4" : "w-full",
            "h-4",
            className
          )}
        />
      ))}
    </div>
  );
}

export function FullPageLoader() {
  return (
    <div className="flex h-64 items-center justify-center">
      <Loader size="lg" label="Loading PulseAI..." />
    </div>
  );
}
