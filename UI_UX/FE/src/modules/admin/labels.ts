import type { AccessLevel, AccountStatus, ResourceType, Role } from "@/shared/types/api";

export const ROLE_LABEL: Record<Role, string> = {
  normal: "Người dùng",
  teammate: "Teammate (cũ)",
  co_admin: "Co-admin (cũ)",
  admin: "Admin",
};

// Mirrors backend ROLE_RANK; the server is the authority, this only decides which buttons to show.
export const ROLE_RANK: Record<Role, number> = { normal: 0, teammate: 1, co_admin: 2, admin: 3 };
export const OWNER_RANK = 4;

export const STATUS_LABEL: Record<AccountStatus, string> = {
  pending: "Chờ duyệt",
  active: "Hoạt động",
  disabled: "Đã khoá",
};

export const STATUS_STYLE: Record<AccountStatus, string> = {
  pending: "bg-warning/15 text-warning",
  active: "bg-success/15 text-success",
  disabled: "bg-destructive/15 text-destructive",
};

export const RESOURCE_LABEL: Record<ResourceType, string> = {
  folder: "Thư mục",
  database: "Database",
  schema: "Schema",
  container: "Container",
  unit: "Dịch vụ systemd",
  script: "Script",
  ssh: "SSH",
  agent: "Agent",
  project: "Dự án tri thức",
};

export const RESOURCE_PLACEHOLDER: Record<ResourceType, string> = {
  folder: "/home/nhatbang/Task_managemnt",
  database: "fin_cap",
  schema: "fin_cap.news",
  container: "nextcloud_stack-app-1",
  unit: "taskmanage-backend.service",
  script: "backup_fin_cap",
  ssh: "scoped",
  agent: "coding",
  project: "capstone-project",
};

export const ACCESS_LABEL: Record<AccessLevel, string> = {
  read: "Chỉ xem",
  write: "Xem và sửa",
  operate: "Điều khiển",
};

export const EVENT_LABEL: Record<string, string> = {
  "admin.user.update": "Cập nhật người dùng",
  "admin.grant.create": "Cấp quyền",
  "admin.grant.update": "Sửa quyền",
  "admin.grant.delete": "Thu hồi quyền",
  "auth.password.change": "Đổi mật khẩu",
};
