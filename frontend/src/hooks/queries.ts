import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import * as authApi from "@/services/auth";
import * as patientsApi from "@/services/patients";
import * as reportsApi from "@/services/reports";
import * as vitalsApi from "@/services/vitals";
import * as questionnaireApi from "@/services/questionnaire";
import * as analysisApi from "@/services/analysis";
import * as historyApi from "@/services/history";
import { useAuth } from "@/context/AuthContext";
import type { LoginRequest, RegisterRequest } from "@/types/auth";
import type { PatientUpdate } from "@/types/user";
import type { VitalCreate } from "@/types/vitals";
import type { QuestionnaireSubmitRequest } from "@/types/questionnaire";
import type { AnalysisRequest } from "@/types/analysis";

export const queryKeys = {
  profile: ["profile"] as const,
  reports: ["reports"] as const,
  report: (id: number) => ["report", id] as const,
  vitals: ["vitals"] as const,
  questionnaire: (reportId: number) => ["questionnaire", reportId] as const,
  analysis: (reportId: number) => ["analysis", reportId] as const,
  reportHistory: ["reportHistory"] as const,
  trends: ["trends"] as const,
};

export function useLogin() {
  const { setTokens, refreshUser } = useAuth();
  return useMutation({
    mutationFn: (body: LoginRequest) => authApi.login(body),
    onSuccess: async (tokens) => {
      setTokens(tokens);
      await refreshUser();
    },
  });
}

export function useRegister() {
  return useMutation({
    mutationFn: (body: RegisterRequest) => authApi.register(body),
  });
}

export function useProfile() {
  return useQuery({
    queryKey: queryKeys.profile,
    queryFn: patientsApi.getProfile,
  });
}

export function useUpdateProfile() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (body: PatientUpdate) => patientsApi.updateProfile(body),
    onSuccess: () => qc.invalidateQueries({ queryKey: queryKeys.profile }),
  });
}

export function useReports() {
  return useQuery({
    queryKey: queryKeys.reports,
    queryFn: reportsApi.listReports,
  });
}

export function useUploadReport() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ file, title, reportType }: { file: File; title: string; reportType?: string }) =>
      reportsApi.uploadReport(file, title, reportType),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: queryKeys.reports });
      qc.invalidateQueries({ queryKey: queryKeys.reportHistory });
      qc.invalidateQueries({ queryKey: queryKeys.trends });
    },
  });
}

export function useVitals() {
  return useQuery({
    queryKey: queryKeys.vitals,
    queryFn: vitalsApi.listVitals,
  });
}

export function useCreateVital() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (body: VitalCreate) => vitalsApi.createVital(body),
    onSuccess: () => qc.invalidateQueries({ queryKey: queryKeys.vitals }),
  });
}

export function useQuestionnaire(reportId: number | null) {
  return useQuery({
    queryKey: queryKeys.questionnaire(reportId ?? 0),
    queryFn: () => questionnaireApi.getQuestionnaire(reportId!),
    enabled: reportId != null,
  });
}

export function useSubmitQuestionnaire() {
  return useMutation({
    mutationFn: (body: QuestionnaireSubmitRequest) => questionnaireApi.submitQuestionnaire(body),
  });
}

export function useRunAnalysis() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (body: AnalysisRequest) => analysisApi.runAnalysis(body),
    onSuccess: (_data, vars) => {
      qc.setQueryData(queryKeys.analysis(vars.report_id), _data);
    },
  });
}

export function useReportHistory() {
  return useQuery({
    queryKey: queryKeys.reportHistory,
    queryFn: historyApi.getReportHistory,
  });
}

export function useTrends() {
  return useQuery({
    queryKey: queryKeys.trends,
    queryFn: historyApi.getTrends,
  });
}
