import { useQuery } from "@tanstack/react-query";

import { apiRequest } from "@/shared/api/http";

export type Machine = { name: string; gpu: string | null; vram_gb: number | null; status: string; info: Record<string, unknown>; last_heartbeat: string | null; online: boolean };
export type Metric = { split: string; n: number; mcc: number | null; macro_f1: number | null; ic: number | null; ci: Record<string, [number, number]>; confusion: { labels: number[]; matrix: number[][] }; computed_at: string };
export type Run = {
  id: string; experiment: { name: string; direction: string | null; encoder: string | null } | null; name: string; machine: string | null;
  status: "queued" | "running" | "done" | "failed"; params_count: number | null; vram_gb: number | null; train_seconds: number | null;
  config: Record<string, unknown>; started_at: string | null; finished_at: string | null; created_at: string;
};
export type RunEvent = { id: number; ts: string; epoch: number | null; step: number | null; metrics: Record<string, number>; message: string | null };
export type Artifact = { id: string; kind: string; filename: string; sha256: string; size: number; rows: number | null; status: "queued" | "processing" | "done" | "failed"; error: string | null; created_at: string };
export type RunDetail = Run & { events: RunEvent[]; artifacts: Artifact[]; metrics: Metric[] };
export type LeaderRow = Run & { metrics: Metric[]; val: Metric | null };
export type Token = { id: string; name: string; prefix: string; created_at: string; last_used_at: string | null; revoked_at: string | null };

const unlockQ = (unlock: boolean) => (unlock ? "?unlock=1" : "");

export const mlopsApi = {
  stats: () => apiRequest<{ runs_total: number; runs_running: number }>("/mlops/stats"),
  machines: () => apiRequest<Machine[]>("/mlops/machines"),
  runs: () => apiRequest<Run[]>("/mlops/runs"),
  run: (id: string, unlock: boolean) => apiRequest<RunDetail>(`/mlops/runs/${id}${unlockQ(unlock)}`),
  leaderboard: (unlock: boolean) => apiRequest<LeaderRow[]>(`/mlops/leaderboard${unlockQ(unlock)}`),
  tokens: () => apiRequest<Token[]>("/mlops/tokens"),
  createToken: (name: string) => apiRequest<Token & { token: string }>("/mlops/tokens", { method: "POST", body: JSON.stringify({ name }) }),
  revokeToken: (id: string) => apiRequest<void>(`/mlops/tokens/${id}`, { method: "DELETE" }),
};

export const useStats = () => useQuery({ queryKey: ["mlops", "stats"], queryFn: mlopsApi.stats, refetchInterval: 15_000 });
export const useMachines = () => useQuery({ queryKey: ["mlops", "machines"], queryFn: mlopsApi.machines, refetchInterval: 15_000 });
export const useRuns = () => useQuery({ queryKey: ["mlops", "runs"], queryFn: mlopsApi.runs, refetchInterval: 15_000 });
export const useLeaderboard = (unlock: boolean) => useQuery({ queryKey: ["mlops", "leaderboard", unlock], queryFn: () => mlopsApi.leaderboard(unlock), refetchInterval: 15_000 });
export const useRun = (id: string | null, unlock: boolean) =>
  useQuery({ queryKey: ["mlops", "run", id, unlock], queryFn: () => mlopsApi.run(id!, unlock), enabled: Boolean(id), refetchInterval: 15_000 });
export const useTokens = (enabled: boolean) => useQuery({ queryKey: ["mlops", "tokens"], queryFn: mlopsApi.tokens, enabled });

/** 1500000000 → "1.5B", 350000000 → "350M". */
export const params = (n: number | null) => (n == null ? "–" : n >= 1e9 ? (n / 1e9).toFixed(1).replace(/\.0$/, "") + "B" : n >= 1e6 ? Math.round(n / 1e6) + "M" : String(n));
export const dur = (s: number | null) => (s == null ? "–" : s >= 3600 ? (s / 3600).toFixed(1) + " h" : s >= 60 ? Math.round(s / 60) + " ph" : Math.round(s) + " s");
export const m3 = (v: number | null | undefined) => (v == null ? "–" : v.toFixed(3));
export const ci = (c: [number, number] | undefined) => (c ? `[${c[0].toFixed(3)}, ${c[1].toFixed(3)}]` : "");
