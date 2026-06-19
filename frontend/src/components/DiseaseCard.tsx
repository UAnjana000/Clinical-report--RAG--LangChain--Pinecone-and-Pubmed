import { motion } from "framer-motion";
import type { Condition } from "@/types/analysis";

interface DiseaseCardProps {
  condition: Condition;
}

export function DiseaseCard({ condition }: DiseaseCardProps) {
  const pct = Math.round((condition.confidence ?? 0) * 100);
  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className="card space-y-3"
    >
      <div className="flex items-start justify-between gap-3">
        <div>
          <h3 className="text-lg font-semibold text-[#00FFFF]">{condition.name}</h3>
          {condition.specialist ? <p className="text-xs muted">Specialist: {condition.specialist}</p> : null}
        </div>
        <span className="rounded-full border border-[#00FFFF]/40 px-2 py-1 text-xs text-[#00E5FF]">
          {pct}% confidence
        </span>
      </div>
      <div className="h-2 overflow-hidden rounded-full bg-white/5">
        <motion.div
          initial={{ width: 0 }}
          animate={{ width: `${pct}%` }}
          transition={{ duration: 0.6 }}
          className="h-full rounded-full bg-gradient-to-r from-[#00BFFF] to-[#00FFFF]"
        />
      </div>
      <p className="text-sm leading-relaxed">{condition.reasoning}</p>
      {condition.matched_markers?.length ? (
        <div className="flex flex-wrap gap-2">
          {condition.matched_markers.map((m) => (
            <span key={m} className="rounded-md border border-[#00BFFF]/30 px-2 py-0.5 text-xs text-[#9ec8d8]">
              {m}
            </span>
          ))}
        </div>
      ) : null}
    </motion.div>
  );
}
