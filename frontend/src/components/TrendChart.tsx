import { motion } from "framer-motion";
import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { TrendPoint } from "@/types/history";

interface TrendChartProps {
  title: string;
  direction?: string;
  data: TrendPoint[];
}

function directionColor(direction?: string) {
  if (direction === "improving") return "#06d6a0";
  if (direction === "worsening") return "#ff6b6b";
  if (direction === "stable") return "#00E5FF";
  return "#9ec8d8";
}

export function TrendChart({ title, direction, data }: TrendChartProps) {
  const chartData = data.map((d, i) => ({
    idx: i + 1,
    value: d.value,
    label: d.recorded_at ? new Date(d.recorded_at).toLocaleDateString() : `#${i + 1}`,
  }));

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className="card"
    >
      <div className="mb-2 flex items-center justify-between">
        <h4 className="font-medium text-[#00E5FF]">{title}</h4>
        {direction ? (
          <span className="text-xs uppercase tracking-wide" style={{ color: directionColor(direction) }}>
            {direction}
          </span>
        ) : null}
      </div>
      {chartData.length === 0 ? (
        <p className="muted text-sm">No trend data yet</p>
      ) : (
        <div className="h-48">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={chartData}>
              <CartesianGrid stroke="rgba(0,229,255,0.1)" />
              <XAxis dataKey="label" stroke="#9ec8d8" tick={{ fontSize: 11 }} />
              <YAxis stroke="#9ec8d8" tick={{ fontSize: 11 }} />
              <Tooltip
                contentStyle={{
                  background: "#0a0a0a",
                  border: "1px solid rgba(0,255,255,0.3)",
                  borderRadius: 8,
                }}
              />
              <Line
                type="monotone"
                dataKey="value"
                stroke={directionColor(direction)}
                strokeWidth={2}
                dot={{ r: 3, fill: directionColor(direction) }}
                animationDuration={800}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}
    </motion.div>
  );
}
