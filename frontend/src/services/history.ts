import { api } from "./client";
import type { TrendsResponse } from "@/types/history";
import type { Report } from "@/types/report";

export async function getReportHistory(): Promise<Report[]> {
  const { data } = await api.get<Report[]>("/api/history/reports");
  return data;
}

export async function getTrends(): Promise<TrendsResponse> {
  const { data } = await api.get<TrendsResponse>("/api/history/trends");
  return data;
}
