import { lazy, Suspense } from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";

import { INTERNAL_PERMISSION } from "@/app/providers/internal";
import { ProtectedRoute } from "@/modules/auth/components/ProtectedRoute";
import { LoginPage } from "@/modules/auth/pages/LoginPage";
import { LegalPage } from "@/modules/legal/LegalPage";
import { RegisterPage } from "@/modules/auth/pages/RegisterPage";

// Signed-in screens load on demand so the login page stays small.
const AppShell = lazy(() => import("@/app/shell/AppShell").then((m) => ({ default: m.AppShell })));
const OverviewPage = lazy(() => import("@/modules/overview/pages/OverviewPage").then((m) => ({ default: m.OverviewPage })));
const MarketPage = lazy(() => import("@/modules/market/pages/MarketPage").then((m) => ({ default: m.MarketPage })));
const StockDetailPage = lazy(() => import("@/modules/market/pages/StockDetailPage").then((m) => ({ default: m.StockDetailPage })));
const PredictionsPage = lazy(() => import("@/modules/predictions/pages/PredictionsPage").then((m) => ({ default: m.PredictionsPage })));
const BenchmarkPage = lazy(() => import("@/modules/benchmark/pages/BenchmarkPage").then((m) => ({ default: m.BenchmarkPage })));
const MlopsPage = lazy(() => import("@/modules/mlops/pages/MlopsPage").then((m) => ({ default: m.MlopsPage })));
const DataPage = lazy(() => import("@/modules/data/pages/DataPage").then((m) => ({ default: m.DataPage })));
const GraphPage = lazy(() => import("@/modules/data/components/GraphView"));
const PipelinePage = lazy(() => import("@/modules/pipeline/pages/PipelinePage").then((m) => ({ default: m.PipelinePage })));
const SecurityPage = lazy(() => import("@/modules/security/pages/SecurityPage").then((m) => ({ default: m.SecurityPage })));
const AdminPage = lazy(() => import("@/modules/admin/pages/AdminPage").then((m) => ({ default: m.AdminPage })));

const Splash = () => <div className="grid min-h-dvh place-items-center text-white">Đang tải…</div>;

const PAGES = [
  { path: "market", Page: MarketPage },
  { path: "market/:symbol", Page: StockDetailPage },
  { path: "benchmark", Page: BenchmarkPage },
  { path: "security", Page: SecurityPage },
];

const INTERNAL_PAGES = [
  { path: "predictions", Page: PredictionsPage },
  { path: "mlops", Page: MlopsPage },
  { path: "data", Page: DataPage },
  { path: "pipeline", Page: PipelinePage },
];

export function AppRouter() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Navigate replace to="/app" />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/privacy" element={<LegalPage doc="privacy" />} />
        <Route path="/terms" element={<LegalPage doc="terms" />} />

        <Route element={<ProtectedRoute />}>
          <Route
            path="/app"
            element={
              <Suspense fallback={<Splash />}>
                <AppShell />
              </Suspense>
            }
          >
            <Route
              index
              element={
                <Suspense fallback={null}>
                  <OverviewPage />
                </Suspense>
              }
            />
            {PAGES.map(({ path, Page }) => (
              <Route
                key={path}
                path={path}
                element={
                  <Suspense fallback={null}>
                    <Page />
                  </Suspense>
                }
              />
            ))}
            <Route element={<ProtectedRoute permission={INTERNAL_PERMISSION} />}>
              {INTERNAL_PAGES.map(({ path, Page }) => (
                <Route
                  key={path}
                  path={path}
                  element={
                    <Suspense fallback={null}>
                      <Page />
                    </Suspense>
                  }
                />
              ))}
            </Route>
            <Route element={<ProtectedRoute permission="graph:read" />}>
              <Route
                path="graph"
                element={
                  <Suspense fallback={null}>
                    <GraphPage />
                  </Suspense>
                }
              />
            </Route>
            <Route element={<ProtectedRoute permission="admin:read" />}>
              <Route
                path="admin"
                element={
                  <Suspense fallback={null}>
                    <AdminPage />
                  </Suspense>
                }
              />
            </Route>
          </Route>
        </Route>

        <Route path="*" element={<Navigate replace to="/app" />} />
      </Routes>
    </BrowserRouter>
  );
}
