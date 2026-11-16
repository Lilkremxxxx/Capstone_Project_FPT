import { useQuery } from "@tanstack/react-query";

import { apiRequest } from "@/shared/api/http";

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
  /** Gemini without web, re-run 16/11/2026 for sessions whose live run failed (10-13/11). Never scored. */
  backfill_label?: Label | null; backfill_p_up?: number | null; backfill_p_down?: number | null; backfill_p_flat?: number | null;
};
export type ShapDriver = { feature: string; name: string; contrib: number; share: number; present?: boolean };
export type Detail = Row & {
  agent_explanation: string | null; team_explanation: string | null; team_shap: ShapDriver[] | null; team_shap_tilt: number | null;
  backfill_explanation?: string | null; backfill_cutoff?: string | null;
};
export type SessionDetail = {
  session: string; sealed_at: string; files: Record<string, string>;
  runs: { system: string; started_at: string | null; sha: string | null }[]; rows: Row[];
};

const get = <T,>(path: string) => apiRequest<T>(`/benchmark${path}`);

export const useStatus = () => useQuery({ queryKey: ["benchmark", "status"], queryFn: () => get<Status>("/status") });
export const useLeaderboard = () =>
  useQuery({ queryKey: ["benchmark", "leaderboard"], queryFn: () => get<{ cumulative: Cumulative[]; paired: Paired[] }>("/leaderboard") });
export const useSessions = () =>
  useQuery({ queryKey: ["benchmark", "sessions"], queryFn: () => get<SessionItem[]>("/sessions?limit=30") });
export const useSession = (session: string | null) =>
  useQuery({ queryKey: ["benchmark", "session", session], enabled: !!session, queryFn: () => get<SessionDetail>(`/sessions/${session}`) });
export const useTicker = (session: string | null, ticker: string | null) =>
  useQuery({ queryKey: ["benchmark", "ticker", session, ticker], enabled: !!session && !!ticker, queryFn: () => get<Detail>(`/sessions/${session}/${ticker}`) });

export type HistoryItem = Row & { team_explanation: string | null };
/** Every live session of one ticker, newest first (FinSTAR, agent and the outcome once scored). */
export const useTickerHistory = (ticker: string | null) =>
  useQuery({ queryKey: ["benchmark", "history", ticker], enabled: !!ticker, queryFn: () => get<HistoryItem[]>(`/tickers/${ticker}`) });

export const SYSTEM_NAME: Record<string, string> = {
  gemini: "Agent AI có web, tin đến sáng hôm sau (Gemini 3.8 Flash, đến phiên 13/11)",
  gemini_close: "Agent AI có web, tin đến 14:15 (Gemini 3.8 Flash, từ phiên 16/11)",
  team: "FinSTAR (model của nhóm)",
  naive_flat: "Mốc: luôn ĐI NGANG", naive_momentum: "Mốc: động lượng 5 phiên",
};
/** From this session Gemini runs on the evening of day t with sources before 14:15 of t, like FinSTAR (PROTOCOL §8, 16/11). */
export const GEMINI_CLOSE_FROM = "2026-11-16";
/** Shown to admins only (user's decision, 16/11/2026). */
export const ADVANTAGE_NOTE =
  "Lưu ý cho quản trị viên: ở các phiên trước 16/11/2026, Agent AI chạy lúc 07:30 sáng hôm sau và được tìm web không giới hạn giờ, " +
  "nên đã thấy thêm tin tối và tin sáng mà FinSTAR (chỉ dùng tin đến 14:15 ngày t) không có. Ở giai đoạn này Agent có lợi thế thông tin rõ " +
  "so với model của nhóm, nên kết quả của Agent là cận trên, không phải so sánh cân bằng. Từ phiên 16/11, Agent chạy ngay tối ngày t và chỉ " +
  "dùng nguồn đăng trước 14:15, cùng điều kiện với FinSTAR; hai giai đoạn được chấm thành hai dòng riêng.";
export const BACKFILL_NAME = "Agent AI KHÔNG web (Gemini 3.8 Flash) · chạy bù";
/** Shown wherever a back-filled agent forecast replaces an empty live one. */
export const BACKFILL_NOTE =
  "Phiên này agent có web không chạy được (sự cố kỹ thuật, 10–13/11). Bản chạy bù ngày 16/11 không có web và không công cụ: " +
  "chỉ dùng giá, khối ngoại và tin tức nhóm thu thập đăng trước giờ mở cửa phiên kế tiếp. Chỉ để tham khảo, không niêm phong, không tính điểm.";
export const LABEL_VI: Record<Label, string> = { UP: "TĂNG", DOWN: "GIẢM", FLAT: "ĐI NGANG" };
export const MIN_SESSIONS = 40;
// Sealed with the wrong class names (PROTOCOL §8, 27/10). Sealed files never change, so the page has to say it.
export const LABEL_FIX_SESSIONS = ["2026-10-22", "2026-10-23", "2026-10-26"];

export const systemName = (s: string) => SYSTEM_NAME[s] ?? s;
export const dmy = (iso: string) => iso.slice(0, 10).split("-").reverse().join("/");
export const num = (v: number | null, digits = 2) => (v == null ? "–" : v.toLocaleString("vi-VN", { minimumFractionDigits: digits, maximumFractionDigits: digits }));
export const pct = (v: number | null) => (v == null ? "–" : `${num(v * 100, 1)}%`);
export const interval = (lo: number | null, hi: number | null, digits = 2) => (lo == null || hi == null || lo === hi ? "" : ` [${num(lo, digits)}; ${num(hi, digits)}]`);
/** "Khác biệt có ý nghĩa" only when the 95% CI excludes 0 and there are enough sessions: a 1-session CI has zero width. */
export const significant = (lo: number | null, hi: number | null, nSessions: number) => nSessions >= MIN_SESSIONS && lo != null && hi != null && (lo > 0 || hi < 0);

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

// Capturing group: split() keeps the labels, giving [before, head, body, head, body, …].
const SECTION = /(\[DỰ BÁO 5 PHIÊN:[^\]]*\]|Luận điểm chính:|Bằng chứng:|Bối cảnh:|Yếu tố ngược chiều:|Kết luận:)/;
/** One entry per fixed section, whether the text puts them on separate lines or runs them together on one. */
export function parseExplanation(text: string): { head: string | null; body: string }[] {
  const parts = text.split(SECTION);
  const out: { head: string | null; body: string }[] = parts[0].trim() ? [{ head: null, body: parts[0].trim() }] : [];
  for (let i = 1; i < parts.length; i += 2) out.push({ head: parts[i], body: parts[i + 1].trim() });
  return out;
}
