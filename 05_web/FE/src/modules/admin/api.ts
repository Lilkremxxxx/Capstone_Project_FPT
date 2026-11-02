import { apiRequest } from "@/shared/api/http";
import type {
  AccountStatus,
  AdminStatsOut,
  AdminUser,
  AuditLogEntry,
  Grant,
  GrantInput,
  Role,
} from "@/shared/types/api";

const json = (body: unknown) => JSON.stringify(body);

export const adminApi = {
  stats() {
    return apiRequest<AdminStatsOut>("/admin/stats");
  },
  users(status?: AccountStatus) {
    return apiRequest<AdminUser[]>(`/admin/users${status ? `?account_status=${status}` : ""}`);
  },
  patchUser(id: string, body: { account_status?: "active" | "disabled"; role?: Exclude<Role, "admin"> }) {
    return apiRequest<AdminUser>(`/admin/users/${id}`, { method: "PATCH", body: json(body) });
  },
  resetMfa(userId: string) {
    return apiRequest<void>(`/admin/users/${userId}/mfa/reset`, { method: "POST" });
  },
  grants(userId: string) {
    return apiRequest<Grant[]>(`/admin/users/${userId}/grants`);
  },
  createGrant(userId: string, body: GrantInput) {
    return apiRequest<Grant>(`/admin/users/${userId}/grants`, { method: "POST", body: json(body) });
  },
  patchGrant(id: string, body: { allow_destructive?: boolean; access?: string; clear_expiry?: boolean }) {
    return apiRequest<Grant>(`/admin/grants/${id}`, { method: "PATCH", body: json(body) });
  },
  removeGrant(id: string) {
    return apiRequest<void>(`/admin/grants/${id}`, { method: "DELETE" });
  },
  auditLogs(limit = 50) {
    return apiRequest<AuditLogEntry[]>(`/admin/audit-logs?limit=${limit}`);
  },
};
