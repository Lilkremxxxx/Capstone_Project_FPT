import { useAuth } from "@/app/providers/AuthProvider";

/** Permission for the team's internal views (MLOps, data, pipeline, validation, technical notes):
 *  teammate, co_admin and admin (migration 0004_ops_read); the owner (is_superuser) always passes. */
export const INTERNAL_PERMISSION = "ops:read";

/** True for co-admins, admins and the owner (permission admin:read). */
export function useIsAdmin(): boolean {
  const { user, permissions } = useAuth();
  return Boolean(user?.is_superuser) || permissions.includes("admin:read") || permissions.includes("*");
}

/** True for team members and admins; false for ordinary viewers (role `normal`). */
export function useCanSeeInternal(): boolean {
  const { user, permissions } = useAuth();
  return Boolean(user?.is_superuser) || permissions.includes(INTERNAL_PERMISSION) || permissions.includes("*");
}
