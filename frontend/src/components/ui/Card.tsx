/**
 * Reusable card component with Bloomberg-dark styling.
 */
import React from "react";
import { clsx } from "clsx";

interface CardProps {
  children: React.ReactNode;
  className?: string;
  title?: string;
  subtitle?: string;
  headerRight?: React.ReactNode;
  padding?: "sm" | "md" | "lg" | "none";
  glow?: "green" | "red" | "none";
}

const paddingMap = {
  none: "",
  sm: "p-3",
  md: "p-4",
  lg: "p-6",
};

const glowMap = {
  none: "",
  green: "shadow-glow border-pulse-green/20",
  red: "shadow-glow-red border-pulse-red/20",
};

export function Card({
  children,
  className,
  title,
  subtitle,
  headerRight,
  padding = "md",
  glow = "none",
}: CardProps) {
  return (
    <div
      className={clsx(
        "rounded-xl border border-bg-border bg-bg-card",
        "transition-all duration-200",
        glowMap[glow],
        className
      )}
    >
      {(title || headerRight) && (
        <div
          className={clsx(
            "flex items-center justify-between border-b border-bg-border",
            padding !== "none" ? "px-4 py-3" : ""
          )}
        >
          <div>
            {title && (
              <h3 className="text-sm font-semibold text-text-primary tracking-wide uppercase">
                {title}
              </h3>
            )}
            {subtitle && (
              <p className="text-xs text-text-muted mt-0.5">{subtitle}</p>
            )}
          </div>
          {headerRight && <div>{headerRight}</div>}
        </div>
      )}
      <div className={clsx(paddingMap[padding])}>{children}</div>
    </div>
  );
}
