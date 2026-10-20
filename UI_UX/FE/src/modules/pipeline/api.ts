import { useQuery } from "@tanstack/react-query";

import { apiRequest } from "@/shared/api/http";

export type Step = { name: string; ok: boolean; rc: number | null; seconds: number | null };
export type Run = { started: string | null; finished: string | null; ok: boolean; failed_step: string | null; log: string | null; seconds: number; steps: Step[] };
export type PipelineStatus = {
  runs: Run[];
  timers: { unit: string; activates: string; next: string | null; last: string | null }[];
  backups: { dir: string; count: number; total_size: number; latest: { name: string; size: number; mtime: string }[] };
  freshness: { table: string; latest: string | null; error?: string }[];
  now: string;
};

export const usePipelineStatus = () =>
  useQuery({ queryKey: ["pipeline", "status"], queryFn: () => apiRequest<PipelineStatus>("/pipeline/status"), refetchInterval: 60_000 });

/** Age of a data date (YYYY-MM-DD or ISO) relative to `now`: today → "up", 1–3 days → "flat", older/missing → "down". */
export function freshnessTone(latest: string | null, now: string): "up" | "flat" | "down" {
  if (!latest) return "down";
  const hcmDay = (iso: string) => Math.floor((new Date(iso.length === 10 ? iso + "T00:00:00+07:00" : iso).getTime() + 7 * 3_600_000) / 86_400_000);
  const days = hcmDay(now) - hcmDay(latest); // calendar days in Hồ Chí Minh time
  return days <= 0 ? "up" : days <= 3 ? "flat" : "down";
}
