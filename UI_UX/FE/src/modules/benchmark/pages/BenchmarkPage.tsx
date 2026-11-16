import { ChevronRight } from "lucide-react";
import { useEffect, useState } from "react";

import { useCanSeeInternal, useIsAdmin } from "@/app/providers/internal";
import { PageHeader } from "@/components/PageHeader";
import { cn } from "@/lib/utils";
import { errorText } from "@/modules/admin/components/UsersTab";
import {
  ADVANTAGE_NOTE, BACKFILL_NAME, BACKFILL_NOTE, dmy, GEMINI_CLOSE_FROM, expectedResultDate, interval, LABEL_FIX_SESSIONS, LABEL_VI, MIN_SESSIONS, num, parseExplanation, pct, significant, systemName, topProb,
  useLeaderboard, useSession, useSessions, useStatus, useTicker,
  type Detail, type Label, type Row, type SessionDetail,
} from "@/modules/benchmark/api";
import { ShapDrivers } from "@/modules/benchmark/components/ShapDrivers";

const TONE: Record<Label, string> = { UP: "bg-up/15 text-up", DOWN: "bg-down/15 text-down", FLAT: "bg-flat/15 text-flat" };
const dt = (iso: string) => new Date(iso).toLocaleString("vi-VN", { hour: "2-digit", minute: "2-digit", day: "2-digit", month: "2-digit", year: "numeric" });
const TEAM_PENDING = "Chưa có dự báo của FinSTAR cho phiên này.";

const Chip = ({ label }: { label: Label | null }) =>
  label ? <span className={cn("rounded-full px-2 py-0.5 text-xs font-medium", TONE[label])}>{LABEL_VI[label]}</span> : <span className="text-muted-foreground">–</span>;
const Mark = ({ label, outcome }: { label: Label | null; outcome: Label | null }) =>
  label && outcome ? <span className={label === outcome ? "text-up" : "text-down"} aria-label={label === outcome ? "đúng" : "sai"}>{label === outcome ? "✓" : "✗"}</span> : null;

export function BenchmarkPage() {
  const canSeeInternal = useCanSeeInternal();
  const status = useStatus();
  const board = useLeaderboard();
  const sessions = useSessions();
  const s = status.data;
  const err = status.error ?? board.error ?? sessions.error;

  return (
    <div className="space-y-4 p-4 md:p-6">
      <PageHeader
        eyebrow="Benchmark"
        title="Benchmark: Agent vs FinSTAR"
        description={`Dự báo 5 phiên tới của 47 cổ phiếu mỗi ngày: Agent AI có web (Gemini 3.8 Flash) và ${canSeeInternal ? "FinSTAR (LightGBM + Qwen2.5-1.5B LoRA)" : "FinSTAR (model của nhóm)"}, đối chiếu với hai mốc ngây thơ.`}
      />
      {err ? <p role="alert" className="rounded-xl bg-destructive/10 px-3 py-2 text-sm text-destructive">{errorText(err)}</p> : null}
      <p className="text-sm text-muted-foreground">
        {s && s.n_sealed > 0
          ? `Đã niêm phong ${s.n_sealed} phiên (từ ${dmy(s.first!)} đến ${dmy(s.last!)}). ${s.n_scored} phiên đã có kết quả.`
          : s ? "Benchmark bắt đầu từ phiên 22/10/2026; dữ liệu đầu tiên sẽ xuất hiện sau đêm đó." : "Đang tải…"}
      </p>
      <Grading />
      <Leaderboard board={board.data} scored={s?.n_scored ?? 0} />

      <History items={sessions.data ?? []} loading={sessions.isLoading} />
    </div>
  );
}

function Grading() {
  const canSeeInternal = useCanSeeInternal();
  return (
    <details className="surface p-4 text-sm">
      <summary className="cursor-pointer font-semibold">Cách chấm &amp; giao thức</summary>
      <ul className="mt-2 list-disc space-y-1 pl-5 text-muted-foreground">
        <li><b>Nhãn:</b> so với trung vị 47 mã, không phải tăng/giảm tuyệt đối. ĐI NGANG khi |excess| nhỏ hơn ngưỡng riêng của từng mã (0,27 × độ dao động riêng 60 phiên × √5).</li>
        <li><b>Kỳ hạn:</b> từ đóng cửa phiên t đến đóng cửa 5 phiên sau.</li>
        <li><b>Độ chính xác</b>; <b>MCC</b> (−1..1, 0 = như đoán bừa); <b>AUC UP/DOWN</b> (0,5 = ngẫu nhiên); <b>Log-loss</b> (càng thấp càng tốt, đánh giá xác suất có đúng mức tự tin không).</li>
        <li><b>KTC 95%:</b> bootstrap theo phiên, vì các mã cùng phiên biến động cùng nhau.</li>
        <li><b>Kết quả chính đã đăng ký trước:</b> chênh lệch ghép cặp so với mốc ngây thơ. Dưới {MIN_SESSIONS} phiên chỉ mang tính mô tả.</li>
        <li>{canSeeInternal ? <>Chi tiết giao thức: <code>live_benchmark/PROTOCOL.md</code>.</> : "Luật benchmark được chốt trước khi chạy; mọi thay đổi đều được ghi lại công khai."}</li>
      </ul>
    </details>
  );
}

function Leaderboard({ board, scored }: { board?: { cumulative: import("@/modules/benchmark/api").Cumulative[]; paired: import("@/modules/benchmark/api").Paired[] }; scored: number }) {
  const cum = board?.cumulative ?? [];
  const maxSessions = Math.max(0, ...cum.map((c) => c.n_sessions));
  const nOf = (system: string) => cum.find((c) => c.system === system)?.n_sessions;
  const vs = nOf("team") !== nOf("gemini") ? board?.paired.find((p) => p.system === "team" && p.baseline === "gemini") : undefined;
  const isAdmin = useIsAdmin();
  return (
    <section className="surface space-y-3 p-4" aria-label="Bảng xếp hạng">
      <h2 className="text-sm font-semibold">Bảng xếp hạng (cộng dồn)</h2>
      {cum.length === 0 ? (
        <p className="text-sm text-muted-foreground">{scored === 0 ? "Chưa có phiên nào đủ 5 phiên." : "Đang tải…"}</p>
      ) : (
        <>
          {isAdmin && cum.some((c) => c.system === "gemini") ? (
            <p role="note" className="rounded-xl bg-down/10 px-3 py-2 text-sm text-down">{ADVANTAGE_NOTE}</p>
          ) : null}
          {maxSessions < MIN_SESSIONS ? (
            <p role="status" className="rounded-xl bg-flat/15 px-3 py-2 text-sm text-flat">Mới {maxSessions} phiên: kết quả chỉ mang tính mô tả, chưa đủ để kết luận hệ nào tốt hơn.</p>
          ) : null}
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="text-xs text-muted-foreground"><tr><th className="text-left font-medium">Hệ</th><th className="text-right font-medium">Chính xác</th><th className="text-right font-medium">MCC [KTC 95%]</th><th className="text-right font-medium">AUC UP/DOWN</th><th className="text-right font-medium">Log-loss</th><th className="text-right font-medium">Số phiên</th></tr></thead>
              <tbody>
                {cum.map((c) => (
                  <tr key={c.system} className="border-t border-foreground/5">
                    <td className="py-1.5">{systemName(c.system)}</td>
                    <td className="py-1.5 text-right font-mono">{pct(c.acc)}</td>
                    <td className="py-1.5 text-right font-mono">{num(c.mcc)}{interval(c.mcc_lo, c.mcc_hi)}</td>
                    <td className="py-1.5 text-right font-mono">{num(c.auc_updown)}</td>
                    <td className="py-1.5 text-right font-mono">{num(c.logloss)}</td>
                    <td className="py-1.5 text-right font-mono">{c.n_sessions}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {vs?.d_acc != null ? (
            <p className="text-sm text-muted-foreground">FinSTAR và Agent có số phiên khác nhau nên không so trực tiếp cột Chính xác. Trên {vs.n_sessions} phiên chung, FinSTAR {vs.d_acc >= 0 ? "hơn" : "kém"} Agent {num(Math.abs(vs.d_acc) * 100, 1)} điểm %.</p>
          ) : null}
          {board?.paired.length ? (
            <div className="overflow-x-auto">
              <h3 className="mb-1 text-xs font-medium text-muted-foreground">So với mốc (Δ độ chính xác và Δ log-loss, KTC 95%; log-loss âm là tốt hơn)</h3>
              <table className="w-full text-sm">
                <tbody>
                  {board.paired.map((p) => (
                    <tr key={`${p.system}/${p.baseline}`} className="border-t border-foreground/5">
                      <td className="py-1.5">{systemName(p.system)} so với {systemName(p.baseline)}</td>
                      <td className="py-1.5 text-right font-mono">Δ acc {num(p.d_acc)}{interval(p.d_acc_lo, p.d_acc_hi)}{significant(p.d_acc_lo, p.d_acc_hi, p.n_sessions) ? " ★" : ""}</td>
                      <td className="py-1.5 text-right font-mono">Δ log-loss {num(p.d_logloss)}{interval(p.d_logloss_lo, p.d_logloss_hi)}{significant(p.d_logloss_lo, p.d_logloss_hi, p.n_sessions) ? " ★" : ""}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
              <p className="mt-1 text-xs text-muted-foreground">★ khác biệt có ý nghĩa (KTC không chứa 0), chỉ xét khi đủ {MIN_SESSIONS} phiên.</p>
            </div>
          ) : null}
        </>
      )}
    </section>
  );
}

function History({ items, loading }: { items: { session: string; sealed_at: string; n_systems: number }[]; loading: boolean }) {
  const [session, setSession] = useState<string | null>(null);
  const [ticker, setTicker] = useState<string | null>(null);
  const [onlyDiff, setOnlyDiff] = useState(false);
  const [correct, setCorrect] = useState<"all" | "agent" | "team" | "wrong">("all");
  const [query, setQuery] = useState("");
  const isAdmin = useIsAdmin();
  const current = session ?? items[0]?.session ?? null;
  const detail = useSession(current);
  useEffect(() => { setTicker(null); setCorrect("all"); }, [current]);

  if (!loading && items.length === 0) return <p className="surface p-4 text-sm text-muted-foreground">Benchmark bắt đầu từ phiên 22/10/2026; dữ liệu đầu tiên sẽ xuất hiện sau đêm đó.</p>;
  const d = detail.data;
  const rows = (d?.rows ?? []).filter((r) =>
    (!query || r.ticker.includes(query.toUpperCase())) &&
    (!onlyDiff || (r.agent_label !== r.team_label)) &&
    (correct === "all" || (r.outcome != null && (correct === "agent" ? r.agent_label === r.outcome : correct === "team" ? r.team_label === r.outcome : r.agent_label !== r.outcome && r.team_label !== r.outcome))),
  );

  return (
    <section className="space-y-3" aria-label="Lịch sử theo ngày">
      <div className="surface flex flex-wrap items-center gap-3 p-3 text-sm">
        <label className="flex items-center gap-2">Phiên
          <select value={current ?? ""} onChange={(e) => setSession(e.target.value)} className="rounded-lg border border-foreground/10 bg-transparent px-2 py-1">
            {items.map((i) => <option key={i.session} value={i.session}>{dmy(i.session)}</option>)}
          </select>
        </label>
        <label className="flex items-center gap-2">Mã
          <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="VD: FPT" maxLength={5} className="w-20 rounded-lg border border-foreground/10 bg-transparent px-2 py-1 uppercase" />
        </label>
        <label className="flex items-center gap-2"><input type="checkbox" checked={onlyDiff} onChange={(e) => setOnlyDiff(e.target.checked)} />Chỉ mã hai bên dự đoán khác nhau</label>
        <label className="flex items-center gap-2">Kết quả
          <select value={correct} onChange={(e) => setCorrect(e.target.value as typeof correct)} className="rounded-lg border border-foreground/10 bg-transparent px-2 py-1">
            <option value="all">Tất cả</option><option value="agent">Agent đúng</option><option value="team">FinSTAR đúng</option><option value="wrong">Cả hai sai</option>
          </select>
        </label>
      </div>
      {d ? <Transparency d={d} /> : null}
      {current && LABEL_FIX_SESSIONS.includes(current) ? (
        <p role="status" className="rounded-xl bg-flat/15 px-3 py-2 text-sm text-flat">Phiên này có lỗi tên lớp ở FinSTAR (phát hiện 27/10): nhãn ĐI NGANG thực ra là GIẢM của model, xác suất ĐI NGANG và GIẢM bị đổi chỗ, lời giải thích của các mã đó viết theo kịch bản ĐI NGANG. File đã niêm phong giữ nguyên và điểm chính thức chấm theo nhãn này.</p>
      ) : null}
      {isAdmin && current && current < GEMINI_CLOSE_FROM ? (
        <p role="note" className="rounded-xl bg-down/10 px-3 py-2 text-sm text-down">{ADVANTAGE_NOTE}</p>
      ) : null}
      {d && d.rows.some((r) => !r.agent_label && r.backfill_label) ? (
        <p role="status" className="rounded-xl bg-flat/15 px-3 py-2 text-sm text-flat">{BACKFILL_NOTE} Cột Agent hiện bản chạy bù, đánh dấu “chạy bù”.</p>
      ) : null}
      {detail.error ? <p role="alert" className="text-sm text-destructive">{errorText(detail.error)}</p> : null}
      {d ? <p className="text-xs text-muted-foreground">Đang hiện {rows.length}/{d.rows.length} mã{rows.length < d.rows.length ? " theo bộ lọc" : ""}</p> : null}
      <div className="surface overflow-x-auto p-2">
        <table className="w-full text-sm">
          <thead className="text-xs text-muted-foreground"><tr><th className="p-2 text-left font-medium">Mã</th><th className="p-2 text-left font-medium">Agent</th><th className="p-2 text-left font-medium">FinSTAR</th><th className="p-2 text-left font-medium">Kết quả thật</th></tr></thead>
          <tbody>
            {rows.map((r) => <OverviewRow key={r.ticker} r={r} active={r.ticker === ticker} onOpen={() => setTicker(r.ticker === ticker ? null : r.ticker)} />)}
            {d && rows.length === 0 ? <tr><td colSpan={4} className="p-3 text-center text-muted-foreground">Không có mã nào khớp bộ lọc.</td></tr> : null}
          </tbody>
        </table>
      </div>
    </section>
  );
}

function OverviewRow({ r, active, onOpen }: { r: Row; active: boolean; onOpen: () => void }) {
  return (
    <>
    <tr className={cn("cursor-pointer border-t border-foreground/5 hover:bg-foreground/5", active && "bg-foreground/5")} onClick={onOpen}>
      <td className="p-2 font-mono font-medium"><button className="flex items-center gap-1" aria-expanded={active}><ChevronRight aria-hidden className={cn("size-4 text-muted-foreground transition-transform", active && "rotate-90")} />{r.ticker}</button></td>
      <td className="p-2">{!r.agent_label && r.backfill_label
        ? <span title={BACKFILL_NOTE}><Chip label={r.backfill_label} /> <span className="font-mono text-xs text-muted-foreground">{topProb(r.backfill_label, r.backfill_p_up ?? null, r.backfill_p_down ?? null, r.backfill_p_flat ?? null).split(" ").pop()}</span> <Mark label={r.backfill_label} outcome={r.outcome} /> <span className="rounded bg-foreground/10 px-1 text-[10px] text-muted-foreground">chạy bù</span></span>
        : <><Chip label={r.agent_label} /> <span className="font-mono text-xs text-muted-foreground">{topProb(r.agent_label, r.agent_p_up, r.agent_p_down, r.agent_p_flat).split(" ").pop()}</span> <Mark label={r.agent_label} outcome={r.outcome} /></>}</td>
      <td className="p-2">{r.team_label ? <><Chip label={r.team_label} /> <span className="font-mono text-xs text-muted-foreground">{topProb(r.team_label, r.team_p_up, r.team_p_down, r.team_p_flat).split(" ").pop()}</span> <Mark label={r.team_label} outcome={r.outcome} /></> : <span className="text-xs text-muted-foreground">chưa có</span>}</td>
      <td className="p-2">{r.outcome ? <><Chip label={r.outcome} /> <span className="font-mono text-xs">{num(r.excess_pct)}%</span></> : <span className="text-xs text-muted-foreground">chờ kết quả (dự kiến {expectedResultDate(r.session)})</span>}</td>
    </tr>
    {active ? <tr><td colSpan={4} className="p-2"><Compare session={r.session} ticker={r.ticker} onClose={onOpen} /></td></tr> : null}
    </>
  );
}

function Transparency({ d }: { d: SessionDetail }) {
  const [open, setOpen] = useState<string | null>(null);
  return (
    <div className="surface space-y-1 p-3 text-xs text-muted-foreground" aria-label="Minh bạch">
      <p>Dự đoán được ghi, băm sha256 và lưu git + máy chủ trước khi có kết quả; mỗi phiên chỉ niêm phong một lần. Niêm phong lúc <b>{dt(d.sealed_at)}</b>.</p>
      <details>
        <summary className="cursor-pointer">Chi tiết niêm phong</summary>
        <div className="mt-1 space-y-1">
          {d.runs.map((r) => (r.started_at ? <p key={r.system}>{systemName(r.system)} bắt đầu chạy lúc {dt(r.started_at)}</p>
            : r.system === "team" ? <p key={r.system}>{systemName(r.system)}: file phiên này không ghi giờ chạy (có từ phiên 29/10)</p> : null))}
          {Object.entries(d.files).map(([name, sha]) => (
            <p key={name} className="font-mono">{name}: <button className="underline" onClick={() => setOpen(open === name ? null : name)}>{open === name ? sha : `${sha.slice(0, 12)}…`}</button></p>
          ))}
        </div>
      </details>
      {d.session >= GEMINI_CLOSE_FROM
        ? <p>Cùng mốc thông tin: FinSTAR dùng dữ liệu nhóm thu thập (giá đến hết phiên, tin tức đến 14:15 của phiên); Agent chạy ngay tối ngày phiên và chỉ được dùng nguồn web đăng trước 14:15 của phiên.</p>
        : <p>Khác biệt thông tin: FinSTAR chỉ dùng dữ liệu nhóm thu thập (giá đến hết phiên, tin tức đến 14:15 của phiên). Agent tự tìm web đến lúc bắt đầu chạy (giờ ghi ở trên, thường 07:30 sáng phiên kế tiếp), nên thấy thêm tin ra sau giờ đóng cửa; lợi thế này nghiêng về agent.</p>}
    </div>
  );
}

function Compare({ session, ticker, onClose }: { session: string; ticker: string; onClose: () => void }) {
  const q = useTicker(session, ticker);
  const d = q.data;
  if (q.error) return <p role="alert" className="text-sm text-destructive">{errorText(q.error)}</p>;
  if (!d) return <div className="surface h-24 animate-pulse" aria-hidden />;
  return (
    <section className="surface space-y-3 p-4" aria-label={`So sánh ${ticker}`}>
      <div className="flex items-center justify-between"><h2 className="text-sm font-semibold">{ticker} · phiên {dmy(session)}</h2><button onClick={onClose} className="text-xs text-muted-foreground hover:text-foreground">▲ Thu gọn</button></div>
      <div className="grid gap-4 md:grid-cols-2">
        {!d.agent_label && d.backfill_label
          ? <Side title={BACKFILL_NAME} label={d.backfill_label} p={[d.backfill_p_up ?? null, d.backfill_p_flat ?? null, d.backfill_p_down ?? null]} text={d.backfill_explanation ?? null} empty="Không có lời giải thích" note={BACKFILL_NOTE} />
          : <Side title={systemName("gemini")} label={d.agent_label} p={[d.agent_p_up, d.agent_p_flat, d.agent_p_down]} text={d.agent_explanation} empty="Không có lời giải thích" />}
        <Side title={systemName("team")} label={d.team_label} p={[d.team_p_up, d.team_p_flat, d.team_p_down]} text={d.team_explanation} empty={d.team_label ? "Không có lời giải thích" : TEAM_PENDING} />
      </div>
      <ShapDrivers d={d} />
      <p className="text-sm">Kết quả thật: {d.outcome ? <><Chip label={d.outcome} /> <span className="font-mono">excess {num(d.excess_pct)}%</span></> : <span className="text-muted-foreground">chờ kết quả (sau 5 phiên, dự kiến {expectedResultDate(session)})</span>}</p>
    </section>
  );
}

function Side({ title, label, p, text, empty, note }: { title: string; label: Label | null; p: (number | null)[]; text: Detail["agent_explanation"]; empty: string; note?: string }) {
  const bars: [string, string, number | null][] = [["TĂNG", "bg-up", p[0]], ["ĐI NGANG", "bg-flat", p[1]], ["GIẢM", "bg-down", p[2]]];
  return (
    <div className="space-y-2 rounded-xl border border-foreground/10 p-3">
      <div className="flex items-center justify-between gap-2"><h3 className="text-sm font-medium">{title}</h3><Chip label={label} /></div>
      {note ? <p role="note" className="rounded-lg bg-flat/15 px-2 py-1 text-xs text-flat">{note}</p> : null}
      {label ? bars.map(([name, color, v]) => (
        <div key={name} className="flex items-center gap-2 text-xs">
          <span className="w-16 text-muted-foreground">{name}</span>
          <div className="h-2 flex-1 rounded bg-foreground/10"><div className={cn("h-2 rounded", color)} style={{ width: `${Math.round((v ?? 0) * 100)}%` }} /></div>
          <span className="w-12 text-right font-mono">{pct(v)}</span>
        </div>
      )) : null}
      {/* React escapes the text; whitespace-pre-wrap keeps the line breaks. */}
      {text?.trim()
        ? <div className="space-y-1 text-sm">{parseExplanation(text).map((s, i) => <p key={i} className="whitespace-pre-wrap">{s.head ? <b>{s.head} </b> : null}{s.body}</p>)}</div>
        : <p className="text-sm text-muted-foreground">{empty}</p>}
    </div>
  );
}
