import axios, { type AxiosError, type InternalAxiosRequestConfig } from "axios";
import { API_BASE_URL } from "@/constants";
import type { TokenPair } from "@/types/auth";

const _SS_ACCESS = "dc_at";
const _SS_REFRESH = "dc_rt";

let accessToken: string | null = null;
let refreshToken: string | null = null;
let refreshPromise: Promise<string | null> | null = null;
let sessionVersion = 0;

type AuthRequestConfig = InternalAxiosRequestConfig & {
  sessionVersion?: number;
  _retry?: boolean;
};

type TokenSetter = (tokens: TokenPair | null) => void;
type LogoutHandler = () => void;

let onTokensUpdated: TokenSetter | null = null;
let onLogout: LogoutHandler | null = null;

export function registerAuthHandlers(setter: TokenSetter, logout: LogoutHandler) {
  onTokensUpdated = setter;
  onLogout = logout;
}

export function setClientTokens(access: string | null, refresh: string | null) {
  if (access !== accessToken || refresh !== refreshToken) {
    sessionVersion += 1;
    refreshPromise = null;
  }
  accessToken = access;
  refreshToken = refresh;
  try {
    if (access) sessionStorage.setItem(_SS_ACCESS, access);
    else sessionStorage.removeItem(_SS_ACCESS);
    if (refresh) sessionStorage.setItem(_SS_REFRESH, refresh);
    else sessionStorage.removeItem(_SS_REFRESH);
  } catch {
    // sessionStorage unavailable (e.g. private-browsing restrictions)
  }
}

export function getClientTokens() {
  try {
    const a = accessToken ?? sessionStorage.getItem(_SS_ACCESS);
    const r = refreshToken ?? sessionStorage.getItem(_SS_REFRESH);
    return { accessToken: a, refreshToken: r };
  } catch {
    return { accessToken, refreshToken };
  }
}

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: { "Content-Type": "application/json" },
});

api.interceptors.request.use((config: AuthRequestConfig) => {
  config.sessionVersion = sessionVersion;
  if (accessToken) {
    config.headers.Authorization = `Bearer ${accessToken}`;
  }
  return config;
});

async function refreshAccessToken(version: number): Promise<string | null> {
  if (!refreshToken) return null;
  const { data } = await axios.post<TokenPair>(`${API_BASE_URL}/api/auth/refresh`, {
    refresh_token: refreshToken,
  });
  if (version !== sessionVersion) return null;
  accessToken = data.access_token;
  refreshToken = data.refresh_token;
  onTokensUpdated?.(data);
  return accessToken;
}

api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const original = error.config as AuthRequestConfig | undefined;
    if (error.response?.status !== 401 || !original || original._retry) {
      return Promise.reject(error);
    }
    const version = original.sessionVersion;
    if (version !== sessionVersion || !refreshToken) {
      return Promise.reject(error);
    }

    original._retry = true;
    try {
      if (!refreshPromise) {
        refreshPromise = refreshAccessToken(version).finally(() => {
          if (version === sessionVersion) refreshPromise = null;
        });
      }
      const newToken = await refreshPromise;
      if (version !== sessionVersion) return Promise.reject(error);
      if (!newToken) {
        onLogout?.();
        return Promise.reject(error);
      }
      original.headers.Authorization = `Bearer ${newToken}`;
      return api(original);
    } catch {
      if (version === sessionVersion) onLogout?.();
      return Promise.reject(error);
    }
  },
);

export function getErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data as { detail?: string | Array<{ msg: string }> } | undefined;
    if (typeof detail?.detail === "string") return detail.detail;
    if (Array.isArray(detail?.detail)) return detail.detail.map((d) => d.msg).join(", ");
    return error.message;
  }
  if (error instanceof Error) return error.message;
  return "Something went wrong";
}
