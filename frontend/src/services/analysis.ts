import { api } from "./client";
import type { AnalysisRequest, AnalysisResult } from "@/types/analysis";

export async function runAnalysis(body: AnalysisRequest): Promise<AnalysisResult> {
  const { data } = await api.post<AnalysisResult>("/api/analysis", body);
  return data;
}
