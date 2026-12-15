import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import { useQueryClient } from "@tanstack/react-query";
import { getProfile } from "@/services/patients";
import {
  getClientTokens,
  registerAuthHandlers,
  setClientTokens,
} from "@/services/client";
import type { TokenPair } from "@/types/auth";
import type { User } from "@/types/user";

interface AuthContextValue {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  startSession: (tokens: TokenPair) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const queryClient = useQueryClient();
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  const logout = useCallback(() => {
    setUser(null);
    setClientTokens(null, null);
    queryClient.clear();
  }, [queryClient]);

  const startSession = useCallback(async (pair: TokenPair) => {
    setClientTokens(pair.access_token, pair.refresh_token);
    try {
      setUser(await getProfile());
    } catch (error) {
      setClientTokens(null, null);
      throw error;
    }
  }, []);

  useEffect(() => {
    registerAuthHandlers(
      (pair) => {
        if (pair) setClientTokens(pair.access_token, pair.refresh_token);
        else logout();
      },
      logout,
    );
  }, [logout]);

  useEffect(() => {
    let active = true;
    async function bootstrap() {
      const stored = getClientTokens();
      if (!stored.accessToken) {
        setIsLoading(false);
        return;
      }
      setClientTokens(stored.accessToken, stored.refreshToken);
      try {
        const profile = await getProfile();
        if (active) setUser(profile);
      } catch {
        if (active) logout();
      } finally {
        if (active) setIsLoading(false);
      }
    }
    void bootstrap();
    return () => {
      active = false;
    };
  }, [logout]);

  const value = useMemo(
    () => ({
      user,
      isAuthenticated: Boolean(user),
      isLoading,
      startSession,
      logout,
    }),
    [user, isLoading, startSession, logout],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
