import { api } from "./client";
import type { Report, UploadResult } from "@/types/report";

export async function listReports(): Promise<Report[]> {
  const { data } = await api.get<Report[]>("/api/reports");
  return data;
}

export async function getReport(reportId: number): Promise<Report> {
  const { data } = await api.get<Report>(`/api/reports/${reportId}`);
  return data;
}

export async function uploadReport(file: File, title: string, reportType?: string): Promise<UploadResult> {
  const form = new FormData();
  form.append("file", file);
  form.append("title", title);
  if (reportType) form.append("report_type", reportType);
  const { data } = await api.post<UploadResult>("/api/reports", form, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return data;
}
