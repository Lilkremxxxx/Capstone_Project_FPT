import { Navigate, Outlet, useLocation } from "react-router-dom";

import { useAuth } from "@/app/providers/AuthProvider";

type ProtectedRouteProps = {
  permission?: string;
  ownerOnly?: boolean;
};

export const SECURITY_PATH = "/app/security";

export function ProtectedRoute({ permission, ownerOnly }: ProtectedRouteProps) {
  const { ready, user, permissions, mfaSetupRequired } = useAuth();
  const location = useLocation();

  if (!ready) {
    return <div className="centered-page">Loading session...</div>;
  }
  if (!user) {
    return <Navigate to="/login" replace />;
  }
  // Admins must turn on two-factor first; the server enforces it too, this just shows the way.
  if (mfaSetupRequired && location.pathname !== SECURITY_PATH) {
    return <Navigate to={SECURITY_PATH} replace />;
  }
  if ((ownerOnly && !user.is_superuser) || (permission && !user.is_superuser && !permissions.includes(permission))) {
    return <Navigate to="/app" replace />;
  }

  return <Outlet />;
}
