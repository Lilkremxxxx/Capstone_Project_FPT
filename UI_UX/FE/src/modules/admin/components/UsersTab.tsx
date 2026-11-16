import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { Ban, Check, Copy, KeyRound, ShieldOff } from "lucide-react";
import { useState } from "react";

import { useAuth } from "@/app/providers/AuthProvider";
import { Button } from "@/components/ui/button";
import {
  ContextMenu,
  copyItem,
  type MenuItem,
} from "@/components/ui/context-menu";
import { FilterChips } from "@/components/ui/filter-chips";
import { SimpleSelect } from "@/components/ui/select";
import { itemVariants, listVariants } from "@/design/motion";
import { cn } from "@/lib/utils";
import { adminApi } from "@/modules/admin/api";
import { GrantsSheet } from "@/modules/admin/components/GrantsSheet";
import {
  OWNER_RANK,
  ROLE_LABEL,
  ROLE_RANK,
  STATUS_LABEL,
  STATUS_STYLE,
} from "@/modules/admin/labels";
import { ApiError } from "@/shared/api/http";
import type { AccountStatus, AdminUser, Role } from "@/shared/types/api";

const FILTERS: { value: AccountStatus | undefined; label: string }[] = [
  { value: undefined, label: "Tất cả" },
  { value: "pending", label: "Chờ duyệt" },
  { value: "active", label: "Hoạt động" },
  { value: "disabled", label: "Đã khoá" },
];

export const errorText = (error: unknown) =>
  error instanceof ApiError ? error.message : "Có lỗi xảy ra.";

export function UsersTab() {
  const { user: me } = useAuth();
  const queryClient = useQueryClient();
  const [filter, setFilter] = useState<AccountStatus | undefined>();
  const [grantsFor, setGrantsFor] = useState<AdminUser | null>(null);
  const [error, setError] = useState<string | null>(null);

  const usersQuery = useQuery({
    queryKey: ["admin", "users", filter],
    queryFn: () => adminApi.users(filter),
  });
  const patch = useMutation({
    mutationFn: ({
      id,
      body,
    }: {
      id: string;
      body: Parameters<typeof adminApi.patchUser>[1];
    }) => adminApi.patchUser(id, body),
    onSuccess: () => {
      setError(null);
      void queryClient.invalidateQueries({ queryKey: ["admin"] });
    },
    onError: (err) => setError(errorText(err)),
  });

  const resetMfa = useMutation({
    mutationFn: (id: string) => adminApi.resetMfa(id),
    onSuccess: () => {
      setError(null);
      void queryClient.invalidateQueries({ queryKey: ["admin"] });
    },
    onError: (err) => setError(errorText(err)),
  });

  // Shared by the row buttons and the right-click menu.
  const setStatus = (u: AdminUser) =>
    patch.mutate({
      id: u.id,
      body: {
        account_status: u.account_status === "active" ? "disabled" : "active",
      },
    });
  const statusLabel = (u: AdminUser) =>
    u.account_status === "pending"
      ? "Duyệt"
      : u.account_status === "active"
        ? "Khoá"
        : "Mở lại";
  const confirmResetMfa = (u: AdminUser) => {
    if (
      window.confirm(
        `Đặt lại xác thực 2 bước của ${u.email}? Họ sẽ bị đăng xuất và phải thiết lập lại.`,
      )
    )
      resetMfa.mutate(u.id);
  };
  const menuFor = (u: AdminUser, manageable: boolean): MenuItem[] => [
    ...(manageable
      ? [
          {
            label: statusLabel(u),
            icon: u.account_status === "active" ? Ban : Check,
            destructive: u.account_status === "active",
            disabled: patch.isPending,
            onSelect: () => setStatus(u),
          },
          { label: "Quyền", icon: KeyRound, onSelect: () => setGrantsFor(u) },
          ...(u.totp_enabled
            ? [
                {
                  label: "Đặt lại 2FA",
                  icon: ShieldOff,
                  destructive: true,
                  disabled: resetMfa.isPending,
                  onSelect: () => confirmResetMfa(u),
                },
              ]
            : []),
        ]
      : []),
    copyItem("Sao chép email", u.email, Copy),
  ];

  const myRank = me?.is_superuser ? OWNER_RANK : ROLE_RANK.co_admin;
  const canManage = (target: AdminUser) =>
    target.id !== me?.id &&
    myRank > (target.is_superuser ? OWNER_RANK : ROLE_RANK[target.role]);
  // Since 16/11/2026: Admin (the superuser account) makes co-admins; co-admins manage ordinary users.
  const assignable: Role[] = me?.is_superuser ? ["normal", "co_admin"] : ["normal"];

  return (
    <div className="space-y-4">
      <FilterChips
        label="Lọc theo trạng thái"
        options={FILTERS.map(({ value, label }) => ({
          value: value ?? "all",
          label,
        }))}
        value={filter ?? "all"}
        onChange={(v) =>
          setFilter(v === "all" ? undefined : (v as AccountStatus))
        }
      />

      {error ? (
        <p
          role="alert"
          className="rounded-xl bg-destructive/10 px-3 py-2 text-sm text-destructive"
        >
          {error}
        </p>
      ) : null}
      {usersQuery.error ? (
        <p
          role="alert"
          className="rounded-xl bg-destructive/10 px-3 py-2 text-sm text-destructive"
        >
          {errorText(usersQuery.error)}
        </p>
      ) : null}

      <motion.ul
        variants={listVariants}
        initial="initial"
        animate="animate"
        key={String(filter)}
        className="space-y-3"
      >
        {usersQuery.isLoading
          ? [0, 1, 2].map((i) => (
              <li key={i} className="surface h-24 animate-pulse" aria-hidden />
            ))
          : null}
        {usersQuery.data?.length === 0 ? (
          <li className="surface p-6 text-center text-muted-foreground">
            Không có người dùng.
          </li>
        ) : null}
        {usersQuery.data?.map((u) => {
          const manageable = canManage(u);
          return (
            <ContextMenu key={u.id} items={menuFor(u, manageable)}>
              <motion.li
                variants={itemVariants}
                className="surface flex flex-col gap-3 p-4 lg:flex-row lg:items-center"
              >
                <div className="flex min-w-0 flex-1 items-center gap-3">
                  <span
                    className="grid size-11 shrink-0 place-items-center rounded-full bg-foreground/10 font-semibold"
                    aria-hidden
                  >
                    {u.full_name.slice(0, 1).toUpperCase()}
                  </span>
                  <div className="min-w-0">
                    <p className="truncate font-medium">{u.full_name}</p>
                    <p className="truncate text-sm text-muted-foreground">
                      {u.email}
                    </p>
                  </div>
                </div>

                <div className="flex flex-wrap items-center gap-2">
                  <span
                    className={cn(
                      "rounded-full px-3 py-1 text-xs font-medium",
                      STATUS_STYLE[u.account_status],
                    )}
                  >
                    {STATUS_LABEL[u.account_status]}
                  </span>
                  {u.email_verified ? null : (
                    <span
                      className="rounded-full bg-warning/15 px-3 py-1 text-xs font-medium text-warning"
                      title="Người đăng ký chưa chứng minh sở hữu email này"
                    >
                      Email chưa xác minh
                    </span>
                  )}
                  {manageable ? (
                    <SimpleSelect
                      aria-label={`Vai trò của ${u.full_name}`}
                      className="w-auto min-w-36"
                      value={u.role}
                      disabled={patch.isPending}
                      onChange={(role) =>
                        patch.mutate({ id: u.id, body: { role } })
                      }
                      options={assignable.map((r) => ({
                        value: r,
                        label: ROLE_LABEL[r],
                      }))}
                    />
                  ) : (
                    <span className="rounded-full border border-foreground/15 px-3 py-1 text-xs font-medium">
                      {u.is_superuser ? "Admin" : ROLE_LABEL[u.role]}
                    </span>
                  )}
                </div>

                {manageable ? (
                  <div className="flex flex-wrap items-center gap-2">
                    <Button
                      variant={
                        u.account_status === "pending" ? "default" : "outline"
                      }
                      className="h-11 rounded-xl"
                      disabled={patch.isPending}
                      onClick={() => setStatus(u)}
                    >
                      {statusLabel(u)}
                    </Button>
                    {u.totp_enabled ? (
                      <Button
                        variant="outline"
                        className="h-11 rounded-xl"
                        disabled={resetMfa.isPending}
                        onClick={() => confirmResetMfa(u)}
                      >
                        Đặt lại 2FA
                      </Button>
                    ) : null}
                    <Button
                      variant="outline"
                      className="h-11 rounded-xl"
                      onClick={() => setGrantsFor(u)}
                    >
                      <KeyRound aria-hidden /> Quyền
                    </Button>
                  </div>
                ) : null}
              </motion.li>
            </ContextMenu>
          );
        })}
      </motion.ul>

      <GrantsSheet user={grantsFor} onClose={() => setGrantsFor(null)} />
    </div>
  );
}
