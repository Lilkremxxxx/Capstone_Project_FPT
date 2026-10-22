import { useQuery } from "@tanstack/react-query";

import { apiRequest } from "@/shared/api/http";

import mock from "./mock/benchmark.json";

export type Label = "UP" | "DOWN" | "FLAT";
export type Status = { n_sealed: number; first: string | null; last: string | null; n_scored: number };
export type Cumulative = {
  system: string; n_sessions: number; n: number; acc: number | null; mcc: number | null; mcc_lo: number | null; mcc_hi: number | null;
  f1_macro: number | null; auc_updown: number | null; logloss: number | null; updated_at: string;
};
export type Paired = {
  system: string; baseline: string; n_sessions: number; d_acc: number | null; d_acc_lo: number | null; d_acc_hi: number | null;
  d_logloss: number | null; d_logloss_lo: number | null; d_logloss_hi: number | null; updated_at: string;
};
export type SessionItem = { session: string; sealed_at: string; n_systems: number };
export type Row = {
  session: string; ticker: string; outcome: Label | null; excess_pct: number | null;
  agent_label: Label | null; agent_p_up: number | null; agent_p_down: number | null; agent_p_flat: number | null;
  team_label: Label | null; team_p_up: number | null; team_p_down: number | null; team_p_flat: number | null;
};
export type Detail = Row & { agent_explanation: string | null; team_explanation: string | null };
export type SessionDetail = {
  session: string; sealed_at: string; files: Record<string, string>;
  runs: { system: string; started_at: string; sha: string | null }[]; rows: Row[];
};

// TEMPORARY: serves mock/benchmark.json instead of the API. After the first real session is sealed (22/10 night),
// set this to false (and delete the mock/ folder together with its two imports in this file and BenchmarkPage).
export const MOCK = true;
const get = <T,>(path: string, fake: () => T) => (MOCK ? Promise.resolve(fake()) : apiRequest<T>(`/benchmark${path}`));
const details = mock.details as unknown as Record<string, SessionDetail>;
const explanations = mock.explanations as Record<string, string>;

export const useStatus = () => useQuery({ queryKey: ["benchmark", "status"], queryFn: () => get<Status>("/status", () => mock.status) });
export const useLeaderboard = () =>
  useQuery({ queryKey: ["benchmark", "leaderboard"], queryFn: () => get<{ cumulative: Cumulative[]; paired: Paired[] }>("/leaderboard", () => mock.leaderboard) });
export const useSessions = () =>
  useQuery({ queryKey: ["benchmark", "sessions"], queryFn: () => get<SessionItem[]>("/sessions?limit=30", () => mock.sessions) });
export const useSession = (session: string | null) =>
  useQuery({ queryKey: ["benchmark", "session", session], enabled: !!session, queryFn: () => get<SessionDetail>(`/sessions/${session}`, () => details[session!]) });
export const useTicker = (session: string | null, ticker: string | null) =>
  useQuery({
    queryKey: ["benchmark", "ticker", session, ticker], enabled: !!session && !!ticker,
    queryFn: () => get<Detail>(`/sessions/${session}/${ticker}`, () => ({ ...details[session!].rows.find((r) => r.ticker === ticker)!, agent_explanation: explanations[`${session}/${ticker}/agent`] ?? null, team_explanation: explanations[`${session}/${ticker}/team`] ?? null })),
  });

export const SYSTEM_NAME: Record<string, string> = {
  gemini: "Agent AI có web (Gemini 3.8 Flash)", team: "FinSTAR (model của nhóm)",
  naive_flat: "Mốc: luôn ĐI NGANG", naive_momentum: "Mốc: động lượng 5 phiên",
};
export const LABEL_VI: Record<Label, string> = { UP: "TĂNG", DOWN: "GIẢM", FLAT: "ĐI NGANG" };
export const MIN_SESSIONS = 40;

export const systemName = (s: string) => SYSTEM_NAME[s] ?? s;
export const dmy = (iso: string) => iso.slice(0, 10).split("-").reverse().join("/");
export const num = (v: number | null, digits = 2) => (v == null ? "–" : v.toLocaleString("vi-VN", { minimumFractionDigits: digits, maximumFractionDigits: digits }));
export const pct = (v: number | null) => (v == null ? "–" : `${num(v * 100, 1)}%`);
export const interval = (lo: number | null, hi: number | null, digits = 2) => (lo == null || hi == null ? "" : ` [${num(lo, digits)}; ${num(hi, digits)}]`);
/** "Khác biệt có ý nghĩa" only when the 95% CI excludes 0. */
export const significant = (lo: number | null, hi: number | null) => lo != null && hi != null && (lo > 0 || hi < 0);

/** Label with the largest probability, e.g. "TĂNG 45%". */
export function topProb(label: Label | null, up: number | null, down: number | null, flat: number | null): string {
  if (!label) return "–";
  return `${LABEL_VI[label]} ${pct(Math.max(up ?? 0, down ?? 0, flat ?? 0))}`;
}

// shortcut: weekdays only, VN exchange holidays ignored; fine for a "dự kiến" hint.
export function expectedResultDate(session: string): string {
  const d = new Date(`${session}T00:00:00Z`);
  for (let n = 0; n < 5; ) {
    d.setUTCDate(d.getUTCDate() + 1);
    if (d.getUTCDay() % 6 !== 0) n++;
  }
  return dmy(d.toISOString());
}

const SECTION = /^(\[DỰ BÁO 5 PHIÊN:[^\]]*\]|Luận điểm chính:|Bằng chứng:|Bối cảnh:|Yếu tố ngược chiều:|Kết luận:)\s*(.*)$/;
/** One entry per line; `head` is the fixed section label (rendered bold) when the line starts with one. */
export function parseExplanation(text: string): { head: string | null; body: string }[] {
  return text.split("\n").filter((l) => l.trim()).map((l) => {
    const m = SECTION.exec(l.trim());
    return m ? { head: m[1], body: m[2] } : { head: null, body: l };
  });
}
