import { motion } from "framer-motion";
import { Card } from "@/components/Card";
import { TrendChart } from "@/components/TrendChart";
import { useReportHistory, useTrends } from "@/hooks/queries";
import { pageVariants } from "@/lib/motion";

const TREND_KEYS = [
  { key: "Hb", label: "Hemoglobin" },
  { key: "HbA1c", label: "HbA1c" },
  { key: "TSH", label: "TSH" },
  { key: "cholesterol", label: "Cholesterol" },
];

export function History() {
  const { data: reports = [] } = useReportHistory();
  const { data: trends } = useTrends();

  return (
    <motion.div variants={pageVariants} initial="initial" animate="animate" className="space-y-6">
      <Card title="Report History">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="muted border-b border-white/10">
              <tr>
                <th className="py-2 pr-4">Title</th>
                <th className="py-2 pr-4">Type</th>
                <th className="py-2 pr-4">Status</th>
                <th className="py-2">Uploaded</th>
              </tr>
            </thead>
            <tbody>
              {reports.map((r) => (
                <tr key={r.id} className="border-b border-white/5">
                  <td className="py-2 pr-4">{r.title}</td>
                  <td className="py-2 pr-4 muted">{r.report_type ?? "—"}</td>
                  <td className="py-2 pr-4">{r.status}</td>
                  <td className="py-2">{new Date(r.uploaded_at).toLocaleString()}</td>
                </tr>
              ))}
              {reports.length === 0 ? (
                <tr>
                  <td colSpan={4} className="py-4 muted">
                    No reports yet
                  </td>
                </tr>
              ) : null}
            </tbody>
          </table>
        </div>
      </Card>

      <div className="grid gap-4 md:grid-cols-2">
        {TREND_KEYS.map(({ key, label }) => {
          const summary = trends?.summaries.find((s) => s.key === key);
          return (
            <TrendChart
              key={key}
              title={label}
              direction={summary?.direction}
              data={trends?.series[key] ?? []}
            />
          );
        })}
      </div>
    </motion.div>
  );
}
