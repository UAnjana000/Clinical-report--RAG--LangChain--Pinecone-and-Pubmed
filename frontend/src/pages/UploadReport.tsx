import { useState } from "react";
import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { UploadCard } from "@/components/UploadCard";
import { Card } from "@/components/Card";
import { Questionnaire } from "@/components/Questionnaire";
import { SAMPLE_LAB_REPORT_URL } from "@/constants";
import { useUploadReport, useQuestionnaire, useSubmitQuestionnaire } from "@/hooks/queries";
import { getErrorMessage } from "@/services/client";
import type { UploadResult } from "@/types/report";
import { pageVariants } from "@/lib/motion";

export function UploadReport() {
  const upload = useUploadReport();
  const submitQ = useSubmitQuestionnaire();
  const [result, setResult] = useState<UploadResult | null>(null);
  const [isLoadingSample, setIsLoadingSample] = useState(false);
  const [sampleError, setSampleError] = useState<string | null>(null);
  const { data: branches = [] } = useQuestionnaire(result?.report.id ?? null);

  async function uploadFile(file: File, title: string) {
    try {
      setResult(await upload.mutateAsync({ file, title, reportType: "bloodwork" }));
    } catch {
      setResult(null);
    }
  }

  async function useSampleReport() {
    setIsLoadingSample(true);
    setSampleError(null);
    upload.reset();
    try {
      const response = await fetch(SAMPLE_LAB_REPORT_URL);
      if (!response.ok || !response.headers.get("content-type")?.includes("application/pdf")) {
        throw new Error("Could not load the sample PDF. Try again or upload a file.");
      }
      const file = new File([await response.blob()], "deepcare-sample-lab-report.pdf", {
        type: "application/pdf",
      });
      await uploadFile(file, "Sample lab report");
    } catch (error) {
      setSampleError(getErrorMessage(error));
    } finally {
      setIsLoadingSample(false);
    }
  }

  return (
    <motion.div variants={pageVariants} initial="initial" animate="animate" className="space-y-6">
      <Card title="Try a sample lab report">
        <p className="text-sm leading-relaxed muted">
          This fictional panel includes hemoglobin, TSH, HbA1c, total cholesterol, and other
          blood test results. Use the sample to try the workflow without entering personal health data.
        </p>
        <div className="mt-4 flex flex-wrap gap-3">
          <button
            type="button"
            className="btn-primary disabled:opacity-50"
            disabled={isLoadingSample || upload.isPending}
            onClick={() => void useSampleReport()}
          >
            {isLoadingSample ? "Parsing sample..." : "Use sample report"}
          </button>
          <a href={SAMPLE_LAB_REPORT_URL} download className="btn-ghost">Download PDF</a>
        </div>
        {sampleError ? <p role="alert" className="mt-3 text-sm text-[#ff6b6b]">{sampleError}</p> : null}
      </Card>
      <UploadCard
        isUploading={upload.isPending || isLoadingSample}
        onUpload={async (file, title) => {
          setSampleError(null);
          await uploadFile(file, title);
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
