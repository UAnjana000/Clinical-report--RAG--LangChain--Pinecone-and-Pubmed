import { useState } from "react";
import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { UploadCard } from "@/components/UploadCard";
import { Card } from "@/components/Card";
import { Questionnaire } from "@/components/Questionnaire";
import { useUploadReport, useQuestionnaire, useSubmitQuestionnaire } from "@/hooks/queries";
import { getErrorMessage } from "@/services/client";
import type { UploadResult } from "@/types/report";
import { pageVariants } from "@/lib/motion";

export function UploadReport() {
  const upload = useUploadReport();
  const submitQ = useSubmitQuestionnaire();
  const [result, setResult] = useState<UploadResult | null>(null);
  const { data: branches = [] } = useQuestionnaire(result?.report.id ?? null);

  return (
    <motion.div variants={pageVariants} initial="initial" animate="animate" className="space-y-6">
      <UploadCard
        isUploading={upload.isPending}
        onUpload={async (file, title) => {
          try {
            const data = await upload.mutateAsync({ file, title, reportType: "bloodwork" });
            setResult(data);
          } catch {
            setResult(null);
          }
        }}
      />
      {upload.isError ? (
        <p className="text-sm text-[#ff6b6b]">{getErrorMessage(upload.error)}</p>
      ) : null}

      {result ? (
        <>
          <Card title={`Parsed ${result.parsed_count} values`}>
            <ul className="space-y-1 text-sm">
              {result.medical_values.map((mv) => (
                <li key={mv.id}>
                  {mv.analyte}: {mv.value} {mv.unit}
                </li>
              ))}
            </ul>
            <Link
              to={`/analysis?reportId=${result.report.id}`}
              className="mt-3 inline-block text-sm text-[#00FFFF]"
            >
              Run analysis →
            </Link>
          </Card>

          <Card title="Questionnaire">
            <Questionnaire
              branches={branches}
              isSubmitting={submitQ.isPending}
              onSubmit={async (answers) => {
                const responses = Object.entries(answers).map(([key, answer]) => {
                  const [finding, question] = key.split("::");
                  return { finding, question, answer };
                });
                await submitQ.mutateAsync({ report_id: result.report.id, responses });
              }}
            />
          </Card>
        </>
      ) : null}
    </motion.div>
  );
}
