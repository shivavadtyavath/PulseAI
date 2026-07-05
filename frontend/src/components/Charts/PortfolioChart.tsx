"use client";
/**
 * PortfolioChart — sparkline using Recharts for watchlist performance.
 */
import { AreaChart, Area, ResponsiveContainer, Tooltip } from "recharts";

interface PortfolioChartProps {
  data: { date: string; value: number }[];
  color?: string;
  height?: number;
}

export function PortfolioChart({ data, color = "#3fb950", height = 60 }: PortfolioChartProps) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <AreaChart data={data}>
        <defs>
          <linearGradient id="grad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="5%" stopColor={color} stopOpacity={0.3} />
            <stop offset="95%" stopColor={color} stopOpacity={0} />
          </linearGradient>
        </defs>
        <Area type="monotone" dataKey="value" stroke={color} fill="url(#grad)"
          strokeWidth={1.5} dot={false} isAnimationActive={false} />
        <Tooltip
          contentStyle={{ background: "#161b22", border: "1px solid #21262d", fontSize: 10 }}
          labelStyle={{ color: "#6e7681" }}
        />
      </AreaChart>
    </ResponsiveContainer>
  );
}

export default PortfolioChart;
