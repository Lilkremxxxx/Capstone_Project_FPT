import { createContext, PropsWithChildren, useContext, useEffect, useMemo, useState } from "react";
import type { AuthResponse, CurrentUserResponse, MfaChallenge, RegisterResponse, UserOut } from "@/shared/types/api";

import { authApi, LoginPayload, type MfaLoginPayload, RegisterPayload } from "@/modules/auth/api";
import { passkeysApi } from "@/modules/auth/passkeys";
import { clearAccessToken, hasSessionHint, setAccessToken } from "@/modules/auth/session";

export type PreviewRole = "normal" | "teammate" | null;

type AuthContextValue = {
  ready: boolean;
  user: UserOut | null;
  permissions: string[];
  mfaSetupRequired: boolean;
  /** Resolves to null when signed in, or to the 2FA challenge token when a code is still needed. */
  login: (payload: LoginPayload) => Promise<MfaChallenge | null>;
  loginWithMfa: (payload: MfaLoginPayload) => Promise<void>;
  loginWithPasskey: () => Promise<void>;
  markMfaDone: () => Promise<void>;
  register: (payload: RegisterPayload) => Promise<RegisterResponse>;
  logout: () => Promise<void>;
  refresh: () => Promise<void>;
  preview: PreviewRole;
  setPreview: (preview: PreviewRole) => void;
  realUser: UserOut | null;
  realPermissions: string[];
  canPreview: boolean;
};

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

const PREVIEW_KEY = "finstar.preview";

function readStoredPreview(): PreviewRole {
  try {
    const raw = sessionStorage.getItem(PREVIEW_KEY);
    if (raw === "normal" || raw === "teammate") return raw;
  } catch {
    // sessionStorage might be restricted
  }
  return null;
}

function writeStoredPreview(value: PreviewRole) {
  try {
    if (value) {
      sessionStorage.setItem(PREVIEW_KEY, value);
    } else {
      sessionStorage.removeItem(PREVIEW_KEY);
    }
  } catch {
    // sessionStorage might be restricted
  }
}

function applyAuthState(
  response: AuthResponse | CurrentUserResponse,
  setUser: (user: UserOut | null) => void,
  setPermissions: (permissions: string[]) => void,
  setMfaSetupRequired: (value: boolean) => void,
) {
  setMfaSetupRequired(response.mfa_setup_required === true);
  setUser(response.user);
  setPermissions(response.permissions);
}

export function AuthProvider({ children }: PropsWithChildren) {
  const [ready, setReady] = useState(false);
  const [realUser, setRealUser] = useState<UserOut | null>(null);
  const [realPermissions, setRealPermissions] = useState<string[]>([]);
  const [mfaSetupRequired, setMfaSetupRequired] = useState(false);
  const [preview, setPreviewState] = useState<PreviewRole>(() => readStoredPreview());

  const canPreview = Boolean(
    realUser?.is_superuser || realPermissions.includes("admin:read") || realPermissions.includes("*"),
  );
  const activePreview: PreviewRole = canPreview ? preview : null;

  const setPreview = (next: PreviewRole) => {
    if (!canPreview && next !== null) return;
    setPreviewState(next);
    writeStoredPreview(next);
  };

  const effectiveUser = useMemo(() => {
    if (!activePreview || !realUser) return realUser;
    return { ...realUser, is_superuser: false };
  }, [activePreview, realUser]);

  const effectivePermissions = useMemo(() => {
    if (!activePreview) return realPermissions;
    return activePreview === "teammate" ? ["ops:read"] : [];
  }, [activePreview, realPermissions]);

  const effectiveMfa = activePreview ? false : mfaSetupRequired;

  const refresh = async () => {
    const response = await authApi.refresh();
    setAccessToken(response.access_token);
    applyAuthState(response, setRealUser, setRealPermissions, setMfaSetupRequired);
  };

  const login = async (payload: LoginPayload) => {
    const response = await authApi.login(payload);
    if ("mfa_required" in response) return response;
    setAccessToken(response.access_token);
    applyAuthState(response, setRealUser, setRealPermissions, setMfaSetupRequired);
    return null;
  };

  const loginWithMfa = async (payload: MfaLoginPayload) => {
    const response = await authApi.loginMfa(payload);
    setAccessToken(response.access_token);
    applyAuthState(response, setRealUser, setRealPermissions, setMfaSetupRequired);
  };

  const loginWithPasskey = async () => {
    const response = await passkeysApi.signIn();
    setAccessToken(response.access_token);
    applyAuthState(response, setRealUser, setRealPermissions, setMfaSetupRequired);
  };

  // After turning 2FA on or off the server's idea of "setup required" changes; ask again.
  const markMfaDone = async () => {
    const me = await authApi.me();
    applyAuthState(me, setRealUser, setRealPermissions, setMfaSetupRequired);
  };

  const register = async (payload: RegisterPayload) => {
    return authApi.register(payload);
  };

  const logout = async () => {
    try {
      await authApi.logout();
    } finally {
      clearAccessToken();
      setRealUser(null);
      setRealPermissions([]);
      setPreviewState(null);
      writeStoredPreview(null);
    }
  };

  useEffect(() => {
    let mounted = true;

    const bootstrap = async () => {
      // Google sign-in lands on /app#signed_in with a fresh refresh cookie, even when the hint was cleared by a logout.
      const fromGoogle = window.location.hash === "#signed_in";
      if (fromGoogle) window.history.replaceState(null, "", window.location.pathname + window.location.search);
      if (!fromGoogle && !hasSessionHint()) {
        setReady(true);
        return;
      }
      try {
        await refresh();
      } catch {
        clearAccessToken();
        if (mounted) {
          setRealUser(null);
          setRealPermissions([]);
        }
      } finally {
        if (mounted) {
          setReady(true);
        }
      }
    };

    void bootstrap();

    return () => {
      mounted = false;
    };
  }, []);

  const value = useMemo<AuthContextValue>(
    () => ({
      ready,
      user: effectiveUser,
      permissions: effectivePermissions,
      mfaSetupRequired: effectiveMfa,
      loginWithMfa,
      loginWithPasskey,
      markMfaDone,
      login,
      register,
      logout,
      refresh,
      preview: activePreview,
      setPreview,
      realUser,
      realPermissions,
      canPreview,
    }),
    [
      ready,
      effectiveUser,
      effectivePermissions,
      effectiveMfa,
      activePreview,
      realUser,
      realPermissions,
      canPreview,
    ],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within AuthProvider");
  }
  return context;
}
