import {
  Brain,
  Scale,
  ChartCandlestick,
  Cpu,
  Database,
  KeyRound,
  LayoutDashboard,
  Orbit,
  ShieldCheck,
  Workflow,
  type LucideIcon,
} from "lucide-react";

import { useAuth } from "@/app/providers/AuthProvider";
import { INTERNAL_PERMISSION } from "@/app/providers/internal";

export type NavItem = {
  to: string;
  label: string;
  icon: LucideIcon;
  end?: boolean;
  permission?: string;
  ownerOnly?: boolean;
};

// Order follows design/DESIGN.md.
export const NAV_ITEMS: NavItem[] = [
  { to: "/app", label: "Tổng quan", icon: LayoutDashboard, end: true },
  { to: "/app/market", label: "Thị trường", icon: ChartCandlestick },
  { to: "/app/predictions", label: "Dự báo", icon: Brain, permission: INTERNAL_PERMISSION },
  { to: "/app/benchmark", label: "Benchmark", icon: Scale },
  { to: "/app/mlops", label: "MLOps", icon: Cpu, permission: INTERNAL_PERMISSION },
  { to: "/app/data", label: "Dữ liệu", icon: Database, permission: INTERNAL_PERMISSION },
  { to: "/app/graph", label: "Đồ thị quan hệ", icon: Orbit, permission: INTERNAL_PERMISSION },
  { to: "/app/pipeline", label: "Pipeline", icon: Workflow, permission: INTERNAL_PERMISSION },
  { to: "/app/admin", label: "Quản trị", icon: ShieldCheck, permission: "admin:read" },
  { to: "/app/security", label: "Bảo mật", icon: KeyRound },
];

export function useVisibleNav(): NavItem[] {
  const { user, permissions } = useAuth();
  return NAV_ITEMS.filter((item) =>
    item.ownerOnly ? Boolean(user?.is_superuser) : !item.permission || user?.is_superuser || permissions.includes(item.permission),
  );
}
