import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { motion } from "framer-motion";
import { Card } from "@/components/Card";
import { Disclaimer } from "@/components/Disclaimer";
import { DiseaseCard } from "@/components/DiseaseCard";
import { RiskGauge } from "@/components/RiskGauge";
import { useReports, useRunAnalysis } from "@/hooks/queries";
import { getErrorMessage } from "@/services/client";
import type { AnalysisResult } from "@/types/analysis";
import { pageVariants } from "@/lib/motion";

export function Analysis() {
  const [params] = useSearchParams();
  const { data: reports = [] } = useReports();
  const runAnalysis = useRunAnalysis();
  const [reportId, setReportId] = useState<number | null>(null);
  const [result, setResult] = useState<AnalysisResult | null>(null);

  useEffect(() => {
    const fromQuery = params.get("reportId");
    if (fromQuery) setReportId(Number(fromQuery));
    else if (reports.length) setReportId(reports.find((r) => r.status === "ready")?.id ?? reports[0].id);
  }, [params, reports]);

  async function handleRun() {
    if (!reportId) return;
    const data = await runAnalysis.mutateAsync({ report_id: reportId });
    setResult(data);
  }

  return (
    <motion.div variants={pageVariants} initial="initial" animate="animate" className="space-y-6">
      <Disclaimer prominent />

      <Card title="Select Report">
        <div className="flex flex-wrap items-end gap-3">
          <select
            className="input max-w-xs"
            value={reportId ?? ""}
            onChange={(e) => setReportId(Number(e.target.value))}
          >
            {reports
              .filter((r) => r.status === "ready")
              .map((r) => (
                <option key={r.id} value={r.id}>
                  {r.title}
                </option>
              ))}
          </select>
          <button type="button" className="btn-primary" disabled={!reportId || runAnalysis.isPending} onClick={() => void handleRun()}>
            {runAnalysis.isPending ? "Analyzing..." : "Run Analysis"}
          </button>
        </div>
        {runAnalysis.isError ? (
          <p className="mt-2 text-sm text-[#ff6b6b]">{getErrorMessage(runAnalysis.error)}</p>
        ) : null}
      </Card>

      {result ? (
        <>
          <div className="grid gap-4 lg:grid-cols-3">
            <div className="lg:col-span-2 space-y-4">
              <h2 className="text-lg font-semibold text-[#00FFFF]">Probable Conditions</h2>
              {result.conditions.map((c) => (
                <DiseaseCard key={c.disease_id ?? c.name} condition={c} />
              ))}
            </div>
            <RiskGauge burden={result.burden} />
          </div>

          <Card title="Recommended Tests">
            <ul className="space-y-3 text-sm">
              {result.recommended_tests.map((t) => (
                <li key={t.test} className="rounded-lg border border-white/5 p-3">
                  <div className="font-medium text-[#00E5FF]">{t.test}</div>
                  <div className="muted">{t.reason}</div>
                  <div className="mt-1">
                    {t.cost_inr != null ? `₹${t.cost_inr}` : "Cost N/A"} · {t.turnaround ?? "Turnaround N/A"}
                  </div>
                </li>
              ))}
            </ul>
          </Card>

          {result.citations.length ? (
            <Card title="Citations">
              <ul className="space-y-2 text-sm muted">
                {result.citations.map((c, i) => (
                  <li key={i}>
                    {c.source}
                    {c.pmid ? ` · PMID ${c.pmid}` : ""}
                    {c.year ? ` · ${c.year}` : ""}
                  </li>
                ))}
              </ul>
            </Card>
          ) : null}

          {result.report ? (
            <Card title="Summary Report">
              <p className="text-sm leading-relaxed">{result.report}</p>
            </Card>
          ) : null}

          <Disclaimer prominent text={result.disclaimer} />
        </>
      ) : null}
    </motion.div>
  );
}
