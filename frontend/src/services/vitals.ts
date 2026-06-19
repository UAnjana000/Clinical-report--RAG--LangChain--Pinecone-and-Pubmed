import { api } from "./client";
import type { Vital, VitalCreate } from "@/types/vitals";

export async function listVitals(): Promise<Vital[]> {
  const { data } = await api.get<Vital[]>("/api/vitals");
  return data;
}

export async function createVital(body: VitalCreate): Promise<Vital> {
  const { data } = await api.post<Vital>("/api/vitals", body);
  return data;
}
