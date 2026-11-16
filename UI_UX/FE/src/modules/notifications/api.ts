import { apiRequest } from "@/shared/api/http";

export type Severity = "info" | "warn" | "critical";

export type AppNotification = {
  id: string;
  kind: string;
  severity: Severity;
  title: string;
  body: string;
  created_at: string;
  read: boolean;
};

export type NotificationSettings = {
  categories: string[];
  muted: string[];
  telegram: boolean;
  telegram_configured: boolean;
};

export const CATEGORY_LABEL: Record<string, string> = {
  resource: "Tài nguyên máy",
  service: "Service lỗi",
  container: "Container",
  security: "Bảo mật & đăng ký",
  script: "Script",
};

export const OPS_CATEGORIES = ["resource", "service", "container", "script"] as const;

export function isOpsCategory(category: string): boolean {
  return (OPS_CATEGORIES as readonly string[]).includes(category);
}

export function isCategoryVisible(category: string, canSeeInternal: boolean): boolean {
  if (category === "knowledge" || category === "Knowledge_OS") return false;
  if (isOpsCategory(category)) return canSeeInternal;
  return true;
}

export function timeAgo(iso: string, now = Date.now()): string {
  const seconds = Math.max(0, Math.round((now - new Date(iso).getTime()) / 1000));
  if (seconds < 60) return "vừa xong";
  if (seconds < 3600) return `${Math.floor(seconds / 60)} phút trước`;
  if (seconds < 86400) return `${Math.floor(seconds / 3600)} giờ trước`;
  return `${Math.floor(seconds / 86400)} ngày trước`;
}

export const notificationsApi = {
  list() {
    return apiRequest<{ unread: number; items: AppNotification[] }>("/notifications?limit=40");
  },
  read(id: string) {
    return apiRequest<void>(`/notifications/${id}/read`, { method: "POST" });
  },
  readAll() {
    return apiRequest<void>("/notifications/read-all", { method: "POST" });
  },
  settings() {
    return apiRequest<NotificationSettings>("/notifications/settings");
  },
  saveSettings(body: { muted: string[]; telegram: boolean }) {
    return apiRequest<NotificationSettings>("/notifications/settings", { method: "PUT", body: JSON.stringify(body) });
  },
  test() {
    return apiRequest<{ created: number; telegram_configured: boolean }>("/notifications/test", { method: "POST" });
  },
};
