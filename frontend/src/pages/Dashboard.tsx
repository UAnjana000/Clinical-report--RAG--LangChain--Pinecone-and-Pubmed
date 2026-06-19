import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { Card } from "@/components/Card";
import { useReports, useTrends } from "@/hooks/queries";
import { pageVariants, staggerContainer, cardVariants } from "@/lib/motion";

export function Dashboard() {
  const { data: reports = [] } = useReports();
  const { data: trends } = useTrends();

  const readyReports = reports.filter((r) => r.status === "ready");
  const latestReport = readyReports[0];
  const trendSummaries = trends?.summaries ?? [];
  const worseningCount = trendSummaries.filter((t) => t.direction === "worsening").length;
  const riskLevel =
    worseningCount >= 2 ? "Elevated" : worseningCount === 1 ? "Moderate" : "Low";

  return (
    <motion.div variants={staggerContainer} initial="initial" animate="animate" className="space-y-6">
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <motion.div variants={cardVariants}>
          <Card title="Total Reports">
            <p className="text-3xl font-bold text-[#00FFFF]">{reports.length}</p>
          </Card>
        </motion.div>
        <motion.div variants={cardVariants}>
          <Card title="Current Risk Level">
            <p className="text-3xl font-bold text-[#00E5FF]">{riskLevel}</p>
          </Card>
        </motion.div>
        <motion.div variants={cardVariants}>
          <Card title="Latest Findings">
            <p className="text-sm">{latestReport ? latestReport.title : "No reports yet"}</p>
            {latestReport ? (
              <Link to={`/analysis?reportId=${latestReport.id}`} className="mt-2 inline-block text-sm text-[#00FFFF]">
                View analysis →
              </Link>
            ) : null}
          </Card>
        </motion.div>
        <motion.div variants={cardVariants}>
          <Card title="Trend Analysis">
            <p className="text-sm muted">
              {trendSummaries.length
                ? `${trendSummaries.filter((t) => t.direction === "improving").length} improving · ${worseningCount} worsening`
                : "Upload reports to build trends"}
            </p>
          </Card>
        </motion.div>
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <motion.div variants={pageVariants}>
          <Card title="Report History">
            <ul className="space-y-2 text-sm">
              {reports.slice(0, 6).map((r) => (
                <li key={r.id} className="flex justify-between border-b border-white/5 pb-2">
                  <span>{r.title}</span>
                  <span className="muted">{r.status}</span>
                </li>
              ))}
              {reports.length === 0 ? <li className="muted">No reports uploaded</li> : null}
            </ul>
          </Card>
        </motion.div>
        <motion.div variants={pageVariants}>
          <Card title="Recent Uploads">
            <ul className="space-y-2 text-sm">
              {reports.slice(0, 4).map((r) => (
                <li key={r.id}>
                  {r.title}{" "}
                  <span className="muted">· {new Date(r.uploaded_at).toLocaleDateString()}</span>
                </li>
              ))}
            </ul>
            <Link to="/upload" className="mt-3 inline-block text-sm text-[#00FFFF]">
              Upload new report →
            </Link>
          </Card>
        </motion.div>
      </div>

      <Card title="Recommended Tests">
        <p className="text-sm muted">
          Run analysis on a ready report to see personalized test recommendations with cost and turnaround.
        </p>
        {latestReport ? (
          <Link to={`/analysis?reportId=${latestReport.id}`} className="mt-2 inline-block text-sm text-[#00FFFF]">
            Analyze latest report →
          </Link>
        ) : null}
      </Card>
    </motion.div>
  );
}
