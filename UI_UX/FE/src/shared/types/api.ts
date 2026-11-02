import type { Preferences } from "@/design/prefs";

export type UserOut = {
  id: string;
  email: string;
  full_name: string;
  account_status: "pending" | "active" | "disabled";
  is_active: boolean;
  is_superuser: boolean;
  email_verified: boolean;
  totp_enabled: boolean;
  preferences: Preferences;
  created_at: string;
  updated_at: string;
};

export type CurrentUserResponse = {
  user: UserOut;
  permissions: string[];
  mfa_setup_required?: boolean;
};

export type MfaMethod = "passkey" | "totp";
export type MfaChallenge = { mfa_required: true; mfa_token: string; methods?: MfaMethod[] }; // methods: preferred first
export type MfaStatus = { enabled: boolean; enabled_at: string | null; recovery_codes_left: number; setup_required: boolean };
export type MfaSetup = { secret: string; otpauth_uri: string; qr_svg: string };

export type AuthResponse = CurrentUserResponse & {
  access_token: string;
  token_type: string;
};

export type RegisterResponse = {
  status: "pending";
  message: string;
};

export type AdminStatsOut = {
  total_users: number;
  pending_users: number;
  active_refresh_sessions: number;
};

export type AccountStatus = "pending" | "active" | "disabled";
export type Role = "normal" | "teammate" | "co_admin" | "admin";
export type ResourceType = "folder" | "database" | "schema" | "container" | "unit" | "script" | "ssh" | "agent" | "project";
export type AccessLevel = "read" | "write" | "operate";

export type AdminUser = {
  id: string;
  email: string;
  full_name: string;
  account_status: AccountStatus;
  role: Role;
  is_superuser: boolean;
  totp_enabled: boolean;
  email_verified: boolean;
  created_at: string;
};

export type Grant = {
  id: string;
  user_id: string;
  resource_type: ResourceType;
  resource_ref: string;
  access: AccessLevel;
  allow_destructive: boolean;
  expires_at: string | null;
  created_at: string;
};

export type GrantInput = {
  resource_type: ResourceType;
  resource_ref: string;
  access: AccessLevel;
  allow_destructive: boolean;
  expires_at: string | null;
};

export type AuditLogEntry = {
  id: string;
  actor_user_id: string | null;
  event_type: string;
  target_type: string;
  target_id: string | null;
  payload: Record<string, unknown>;
  created_at: string;
};
