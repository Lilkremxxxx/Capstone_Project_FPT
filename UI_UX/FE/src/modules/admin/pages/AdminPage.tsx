import { useQuery } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { useState } from "react";

import { useAuth } from "@/app/providers/AuthProvider";
import { PageHeader } from "@/components/PageHeader";
import { itemVariants, listVariants, spring } from "@/design/motion";
import { cn } from "@/lib/utils";
import { adminApi } from "@/modules/admin/api";
import { AuditTab } from "@/modules/admin/components/AuditTab";
import { errorText, UsersTab } from "@/modules/admin/components/UsersTab";

const STATS = [
  { key: "total_users", label: "Người dùng" },
  { key: "pending_users", label: "Chờ duyệt" },
  { key: "active_refresh_sessions", label: "Phiên hoạt động" },
] as const;

const TABS = [
  { id: "users", label: "Người dùng", ownerOnly: false },
  { id: "audit", label: "Nhật ký", ownerOnly: false },
] as const;

export function AdminPage() {
  const { user, canPreview, setPreview } = useAuth();
  const tabs = TABS.filter((t) => !t.ownerOnly || user?.is_superuser);
  const [tab, setTab] = useState<(typeof TABS)[number]["id"]>("users");
  const statsQuery = useQuery({ queryKey: ["admin", "stats"], queryFn: () => adminApi.stats() });

  return (
    <motion.div variants={listVariants} initial="initial" animate="animate" className="space-y-6 p-5 md:p-8">
      <PageHeader eyebrow="Quản trị" title="Người dùng và phân quyền" />

      {canPreview ? (
        <div className="surface flex flex-wrap items-center gap-2 rounded-2xl p-3 text-sm">
          <span className="text-muted-foreground">Xem thử giao diện với quyền:</span>
          <div className="flex gap-2">
            <button
              type="button"
              onClick={() => setPreview("normal")}
              className="rounded-xl border border-foreground/15 px-3 py-1.5 text-xs font-medium hover:bg-foreground/5 transition-colors"
            >
              Người dùng
            </button>
          </div>
        </div>
      ) : null}

      {statsQuery.error ? (
        <p role="alert" className="rounded-xl bg-destructive/10 px-3 py-2 text-sm text-destructive">
          {errorText(statsQuery.error)}
        </p>
      ) : null}

      <div className="grid grid-cols-3 gap-3 sm:gap-4">
        {STATS.map(({ key, label }) => (
          <motion.article key={key} variants={itemVariants} className="surface p-4 sm:p-5">
            <h2 className="text-xs font-medium text-muted-foreground sm:text-sm">{label}</h2>
            {statsQuery.isLoading ? (
              <div className="mt-3 h-9 w-16 animate-pulse rounded-lg bg-foreground/10" aria-label="Đang tải" />
            ) : (
              <p className="mt-2 text-2xl font-semibold tabular-nums sm:text-3xl">{statsQuery.data?.[key] ?? "–"}</p>
            )}
          </motion.article>
        ))}
      </div>

      <div role="tablist" aria-label="Quản trị" className="surface inline-flex gap-1 p-1">
        {tabs.map(({ id, label }) => (
          <button
            key={id}
            type="button"
            role="tab"
            id={`tab-${id}`}
            aria-selected={tab === id}
            aria-controls={`panel-${id}`}
            onClick={() => setTab(id)}
            className={cn("relative h-11 rounded-xl px-5 text-sm font-medium", tab === id ? "" : "text-muted-foreground")}
          >
            {tab === id && (
              <motion.span
                layoutId="admin-tab-pill"
                transition={spring.snappy}
                className="absolute inset-0 rounded-xl border border-foreground/15 bg-foreground/10"
              />
            )}
            <span className="relative">{label}</span>
          </button>
        ))}
      </div>

      <div role="tabpanel" id={`panel-${tab}`} aria-labelledby={`tab-${tab}`}>
        {tab === "users" ? <UsersTab /> : <AuditTab />}
      </div>
    </motion.div>
  );
}
