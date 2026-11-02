import { useQuery } from "@tanstack/react-query";

import type { Bar } from "@/modules/market/api";
import { apiRequest } from "@/shared/api/http";

export type GtDate = { date: string; split: string; label: number | null };
export type GroundTruth = {
  sample_id: string; ticker: string; date: string; split: string; label_direction: number | null; excess_return_5d: number | null;
  forward_return_5d: number | null; raw_close: number | null; raw_ref_price: number | null; explanation_vi: string | null; fact_sheet_vi: string | null;
  groups: Record<string, string | null>;
};
export type Window = { symbol: string; date: string; bars: Bar[]; index: number; horizon_end: string | null };
export type ModelPrediction = {
  sample_id: string; ticker: string; date: string; split: string; label_direction: number | null; excess_return_5d: number | null;
  p_flat: number; p_down: number; p_up: number; pred_excess: number | null; pred_label: number; explanation: string | null;
};
export type RunRow = { id: string; name: string; status: string; experiment: { name: string; encoder: string | null } | null; val: { mcc: number | null } | null };

// nhãn là mã so với trung vị 48 mã HOSE, không phải giá tuyệt đối
export const LABEL = { "-1": "NGANG", "0": "YẾU HƠN", "1": "MẠNH HƠN" } as const;
export const labelText = (v: number | null | undefined) => (v == null ? "–" : LABEL[String(v) as keyof typeof LABEL]);
export const labelTone = (v: number | null | undefined): "up" | "down" | "flat" => (v === 1 ? "up" : v === 0 ? "down" : "flat");
export const GROUPS: [string, string][] = [["ohlcv", "Giá & khối lượng"], ["market", "Thị trường chung"], ["news", "Tin tức"], ["bctc", "Báo cáo tài chính"], ["sector", "Ngành"], ["esg", "ESG"], ["memory", "Bộ nhớ dài hạn"]];

export const useGtDates = (ticker: string, split?: string) =>
  useQuery({ queryKey: ["pred", "dates", ticker, split], queryFn: () => apiRequest<GtDate[]>(`/predictions/dates?ticker=${ticker}${split ? `&split=${split}` : ""}&limit=600`), enabled: Boolean(ticker), staleTime: 300_000 });
export const useGroundTruth = (ticker: string, date: string) =>
  useQuery({ queryKey: ["pred", "gt", ticker, date], queryFn: () => apiRequest<GroundTruth>(`/predictions/ground-truth?ticker=${ticker}&date=${date}`), enabled: Boolean(ticker && date), staleTime: 300_000, retry: false });
export const useWindow = (ticker: string, date: string) =>
  useQuery({ queryKey: ["pred", "window", ticker, date], queryFn: () => apiRequest<Window>(`/predictions/window?ticker=${ticker}&date=${date}&before=40&after=5`), enabled: Boolean(ticker && date), staleTime: 300_000 });
export const useRuns = () => useQuery({ queryKey: ["mlops", "leaderboard", "pred"], queryFn: () => apiRequest<RunRow[]>("/mlops/leaderboard"), staleTime: 60_000 });
export const useRunPredictions = (runId: string, ticker: string, unlock: boolean) =>
  useQuery({ queryKey: ["pred", "run", runId, ticker, unlock], queryFn: () => apiRequest<ModelPrediction[]>(`/mlops/runs/${runId}/predictions?ticker=${ticker}&limit=2000${unlock ? "&unlock=1" : ""}`), enabled: Boolean(runId && ticker), staleTime: 60_000 });

/** 3×3 counts [true][pred] over -1/0/1 plus accuracy; pure for tests. */
export function confusion(rows: { label_direction: number | null; pred_label: number }[]) {
  const idx = (v: number) => v + 1;
  const m = [[0, 0, 0], [0, 0, 0], [0, 0, 0]];
  let hit = 0, n = 0;
  for (const r of rows) {
    if (r.label_direction == null) continue;
    m[idx(r.label_direction)][idx(r.pred_label)]++;
    n++;
    if (r.label_direction === r.pred_label) hit++;
  }
  return { matrix: m, n, accuracy: n ? hit / n : null };
}
