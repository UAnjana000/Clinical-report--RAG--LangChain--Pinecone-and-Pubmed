import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import { useNavigate } from "react-router-dom";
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
  setTokens: (tokens: TokenPair) => void;
  logout: () => void;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const navigate = useNavigate();
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [tokens, setTokensState] = useState<TokenPair | null>(null);

  const logout = useCallback(() => {
    setTokensState(null);
    setUser(null);
    setClientTokens(null, null);
    navigate("/login");
  }, [navigate]);

  const setTokens = useCallback((pair: TokenPair) => {
    setTokensState(pair);
    setClientTokens(pair.access_token, pair.refresh_token);
  }, []);

  const refreshUser = useCallback(async () => {
    const profile = await getProfile();
    setUser(profile);
  }, []);

  useEffect(() => {
    registerAuthHandlers(
      (pair) => {
        if (pair) setTokens(pair);
        else logout();
      },
      logout,
    );
  }, [logout, setTokens]);

  useEffect(() => {
    async function bootstrap() {
      const stored = getClientTokens();
      if (!stored.accessToken) {
        setIsLoading(false);
        return;
      }
      try {
        const profile = await getProfile();
        setUser(profile);
        if (stored.accessToken && stored.refreshToken) {
          setTokensState({
            access_token: stored.accessToken,
            refresh_token: stored.refreshToken,
            token_type: "bearer",
          });
        }
      } catch {
        logout();
      } finally {
        setIsLoading(false);
      }
    }
    void bootstrap();
  }, [logout]);

  useEffect(() => {
    if (tokens && !user) {
      void refreshUser().catch(() => logout());
    }
  }, [tokens, user, refreshUser, logout]);

  const value = useMemo(
    () => ({
      user,
      isAuthenticated: Boolean(tokens?.access_token && user),
      isLoading,
      setTokens,
      logout,
      refreshUser,
    }),
    [user, tokens, isLoading, setTokens, logout, refreshUser],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
