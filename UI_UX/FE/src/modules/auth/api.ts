import type { AuthResponse, CurrentUserResponse, MfaChallenge, MfaSetup, MfaStatus, RegisterResponse } from "@/shared/types/api";

import { apiRequest, refreshSession } from "@/shared/api/http";

export type LoginPayload = {
  email: string;
  password: string;
};

export type RegisterPayload = {
  email: string;
  password: string;
  full_name: string;
};

export type MfaLoginPayload = {
  mfa_token: string;
  code?: string;
  recovery_code?: string;
  passkey?: { state: string; credential: unknown };
};

export const authApi = {
  login(payload: LoginPayload) {
    return apiRequest<AuthResponse | MfaChallenge>("/auth/login", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
  register(payload: RegisterPayload) {
    return apiRequest<RegisterResponse>("/auth/register", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
  loginMfa(payload: MfaLoginPayload) {
    return apiRequest<AuthResponse>("/auth/login/mfa", { method: "POST", body: JSON.stringify(payload) });
  },
  mfaStatus() {
    return apiRequest<MfaStatus>("/auth/mfa");
  },
  mfaSetup() {
    return apiRequest<MfaSetup>("/auth/mfa/setup", { method: "POST" });
  },
  mfaEnable(code: string) {
    return apiRequest<{ recovery_codes: string[] }>("/auth/mfa/enable", { method: "POST", body: JSON.stringify({ code }) });
  },
  mfaRecoveryCodes(code: string) {
    return apiRequest<{ recovery_codes: string[] }>("/auth/mfa/recovery-codes", {
      method: "POST",
      body: JSON.stringify({ code }),
    });
  },
  mfaDisable(payload: { password: string; code?: string; recovery_code?: string }) {
    return apiRequest<void>("/auth/mfa/disable", { method: "POST", body: JSON.stringify(payload) });
  },
  changePassword(payload: { current_password: string; new_password: string }) {
    return apiRequest<void>("/auth/change-password", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
  refresh() {
    return refreshSession();
  },
  logout() {
    return apiRequest<void>("/auth/logout", {
      method: "POST",
    });
  },
  me() {
    return apiRequest<CurrentUserResponse>("/auth/me");
  },
};
