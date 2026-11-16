import { act, renderHook, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { AuthProvider, useAuth } from "./AuthProvider";
import { authApi } from "@/modules/auth/api";

// Node 25's global localStorage has no methods without --localstorage-file; the session hint is mocked instead.
vi.mock("@/modules/auth/session", () => ({ hasSessionHint: () => true, setAccessToken: vi.fn(), clearAccessToken: vi.fn() }));

vi.mock("@/modules/auth/api", () => ({
  authApi: {
    refresh: vi.fn(),
    login: vi.fn(),
    loginMfa: vi.fn(),
    logout: vi.fn(),
    me: vi.fn(),
  },
}));

vi.mock("@/modules/auth/passkeys", () => ({
  passkeysApi: {
    signIn: vi.fn(),
  },
}));

const adminUser = {
  id: "admin-1",
  email: "admin@finstar.vn",
  full_name: "Admin User",
  account_status: "active" as const,
  is_active: true,
  is_superuser: true,
  email_verified: true,
  totp_enabled: true,
  preferences: {} as any,
  created_at: "2026-01-01",
  updated_at: "2026-01-01",
};

const adminResponse = {
  access_token: "admin-token",
  token_type: "bearer",
  user: adminUser,
  permissions: ["admin:read", "admin:users"],
  mfa_setup_required: true,
};

const normalUser = {
  id: "user-1",
  email: "user@finstar.vn",
  full_name: "Normal User",
  account_status: "active" as const,
  is_active: true,
  is_superuser: false,
  email_verified: true,
  totp_enabled: false,
  preferences: {} as any,
  created_at: "2026-01-01",
  updated_at: "2026-01-01",
};

const normalUserResponse = {
  access_token: "user-token",
  token_type: "bearer",
  user: normalUser,
  permissions: [],
  mfa_setup_required: false,
};

describe("AuthProvider role preview", () => {
  beforeEach(() => {
    window.sessionStorage.clear();
    vi.clearAllMocks();
  });

  afterEach(() => {
    window.sessionStorage.clear();
  });

  it("(a) with a real admin and preview 'normal', useAuth().permissions is [] and user.is_superuser is false", async () => {
    vi.mocked(authApi.refresh).mockResolvedValue(adminResponse);

    const { result } = renderHook(() => useAuth(), { wrapper: AuthProvider });
    await waitFor(() => expect(result.current.ready).toBe(true));

    expect(result.current.canPreview).toBe(true);
    expect(result.current.user?.is_superuser).toBe(true);
    expect(result.current.permissions).toEqual(["admin:read", "admin:users"]);

    act(() => {
      result.current.setPreview("normal");
    });

    expect(result.current.preview).toBe("normal");
    expect(result.current.permissions).toEqual([]);
    expect(result.current.user?.is_superuser).toBe(false);
    expect(result.current.mfaSetupRequired).toBe(false);
    expect(result.current.realUser?.is_superuser).toBe(true);
    expect(result.current.realPermissions).toEqual(["admin:read", "admin:users"]);
    expect(window.sessionStorage.getItem("finstar.preview")).toBe("normal");
  });

  it("with a real admin and preview 'teammate', useAuth().permissions is ['ops:read'] and user.is_superuser is false", async () => {
    vi.mocked(authApi.refresh).mockResolvedValue(adminResponse);

    const { result } = renderHook(() => useAuth(), { wrapper: AuthProvider });
    await waitFor(() => expect(result.current.ready).toBe(true));

    act(() => {
      result.current.setPreview("teammate");
    });

    expect(result.current.preview).toBe("teammate");
    expect(result.current.permissions).toEqual(["ops:read"]);
    expect(result.current.user?.is_superuser).toBe(false);
    expect(result.current.mfaSetupRequired).toBe(false);
    expect(window.sessionStorage.getItem("finstar.preview")).toBe("teammate");
  });

  it("exiting preview restores original admin permissions and user state", async () => {
    vi.mocked(authApi.refresh).mockResolvedValue(adminResponse);

    const { result } = renderHook(() => useAuth(), { wrapper: AuthProvider });
    await waitFor(() => expect(result.current.ready).toBe(true));

    act(() => {
      result.current.setPreview("normal");
    });
    expect(result.current.preview).toBe("normal");

    act(() => {
      result.current.setPreview(null);
    });

    expect(result.current.preview).toBeNull();
    expect(result.current.permissions).toEqual(["admin:read", "admin:users"]);
    expect(result.current.user?.is_superuser).toBe(true);
    expect(result.current.mfaSetupRequired).toBe(true);
    expect(window.sessionStorage.getItem("finstar.preview")).toBeNull();
  });

  it("(b) a non-admin cannot enable preview", async () => {
    vi.mocked(authApi.refresh).mockResolvedValue(normalUserResponse);

    const { result } = renderHook(() => useAuth(), { wrapper: AuthProvider });
    await waitFor(() => expect(result.current.ready).toBe(true));

    expect(result.current.canPreview).toBe(false);
    expect(result.current.preview).toBeNull();

    act(() => {
      result.current.setPreview("normal");
    });

    expect(result.current.preview).toBeNull();
    expect(result.current.permissions).toEqual([]);
    expect(result.current.user?.is_superuser).toBe(false);
    expect(window.sessionStorage.getItem("finstar.preview")).toBeNull();

    act(() => {
      result.current.setPreview("teammate");
    });

    expect(result.current.preview).toBeNull();
    expect(result.current.permissions).toEqual([]);
    expect(window.sessionStorage.getItem("finstar.preview")).toBeNull();
  });

  it("ignores stored preview for users without canPreview", async () => {
    window.sessionStorage.setItem("finstar.preview", "normal");
    vi.mocked(authApi.refresh).mockResolvedValue(normalUserResponse);

    const { result } = renderHook(() => useAuth(), { wrapper: AuthProvider });
    await waitFor(() => expect(result.current.ready).toBe(true));

    expect(result.current.canPreview).toBe(false);
    expect(result.current.preview).toBeNull();
    expect(result.current.permissions).toEqual([]);
    expect(result.current.user?.is_superuser).toBe(false);
  });

  it("logout clears preview and session storage", async () => {
    vi.mocked(authApi.refresh).mockResolvedValue(adminResponse);
    vi.mocked(authApi.logout).mockResolvedValue();

    const { result } = renderHook(() => useAuth(), { wrapper: AuthProvider });
    await waitFor(() => expect(result.current.ready).toBe(true));

    act(() => {
      result.current.setPreview("normal");
    });
    expect(result.current.preview).toBe("normal");
    expect(window.sessionStorage.getItem("finstar.preview")).toBe("normal");

    await act(async () => {
      await result.current.logout();
    });

    expect(result.current.preview).toBeNull();
    expect(window.sessionStorage.getItem("finstar.preview")).toBeNull();
    expect(result.current.user).toBeNull();
  });
});
