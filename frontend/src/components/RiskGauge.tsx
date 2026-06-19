import { motion } from "framer-motion";
import { Cell, Pie, PieChart, ResponsiveContainer } from "recharts";
import type { Burden } from "@/types/analysis";

interface RiskGaugeProps {
  burden: Burden;
}

function gaugeColor(classification: string) {
  if (classification === "High") return "#ff6b6b";
  if (classification === "Medium") return "#ffd166";
  return "#06d6a0";
}

export function RiskGauge({ burden }: RiskGaugeProps) {
  const color = gaugeColor(burden.classification);
  const data = [
    { name: "score", value: burden.score * 100 },
    { name: "rest", value: 100 - burden.score * 100 },
  ];

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="card flex flex-col items-center">
      <h3 className="mb-2 text-sm font-semibold uppercase tracking-wide text-[#00E5FF]">Diagnostic Burden</h3>
      <div className="relative h-44 w-44">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={data}
              dataKey="value"
              innerRadius={55}
              outerRadius={75}
              startAngle={180}
              endAngle={0}
              stroke="none"
              animationDuration={900}
            >
              <Cell fill={color} />
              <Cell fill="rgba(255,255,255,0.06)" />
            </Pie>
          </PieChart>
        </ResponsiveContainer>
        <div className="absolute inset-0 flex flex-col items-center justify-center pt-8">
          <span className="text-2xl font-bold" style={{ color }}>
            {burden.classification}
          </span>
          <span className="text-xs muted">score {(burden.score * 100).toFixed(0)}%</span>
        </div>
      </div>
      <div className="mt-2 grid w-full grid-cols-3 gap-2 text-center text-xs muted">
        <div>₹{burden.total_cost_inr.toFixed(0)}</div>
        <div>{burden.total_time_days}d</div>
        <div>{burden.test_count} tests</div>
      </div>
    </motion.div>
  );
}
