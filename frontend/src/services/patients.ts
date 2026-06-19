import { api } from "./client";
import type { PatientUpdate, User } from "@/types/user";

export async function getProfile(): Promise<User> {
  const { data } = await api.get<User>("/api/patients/me");
  return data;
}

export async function updateProfile(body: PatientUpdate): Promise<User> {
  const { data } = await api.put<User>("/api/patients/me", body);
  return data;
}
