import { api } from "./client";
import type {
  ForgotPasswordRequest,
  LoginRequest,
  MessageResponse,
  RegisterRequest,
  ResetPasswordRequest,
  TokenPair,
} from "@/types/auth";
import type { User } from "@/types/user";

export async function login(body: LoginRequest): Promise<TokenPair> {
  const { data } = await api.post<TokenPair>("/api/auth/login", body);
  return data;
}

export async function loginAsGuest(): Promise<TokenPair> {
  const { data } = await api.post<TokenPair>("/api/auth/guest");
  return data;
}

export async function register(body: RegisterRequest): Promise<User> {
  const { data } = await api.post<User>("/api/auth/register", body);
  return data;
}

export async function refresh(refresh_token: string): Promise<TokenPair> {
  const { data } = await api.post<TokenPair>("/api/auth/refresh", { refresh_token });
  return data;
}

export async function forgotPassword(body: ForgotPasswordRequest): Promise<MessageResponse> {
  const { data } = await api.post<MessageResponse>("/api/auth/forgot-password", body);
  return data;
}

export async function resetPassword(body: ResetPasswordRequest): Promise<MessageResponse> {
  const { data } = await api.post<MessageResponse>("/api/auth/reset-password", body);
  return data;
}
