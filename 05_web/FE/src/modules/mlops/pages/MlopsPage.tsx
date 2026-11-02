import { useMutation, useQueryClient } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";

import { useAuth } from "@/app/providers/AuthProvider";
import { PageHeader } from "@/components/PageHeader";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { itemVariants, listVariants } from "@/design/motion";
import { cn, formatBytes, relativeTime } from "@/lib/utils";
import { errorText } from "@/modules/admin/components/UsersTab";
import { ci, dur, m3, type Metric, mlopsApi, params, type Run, type RunEvent, useLeaderboard, useMachines, useRun, useRuns, useStats, useTokens } from "@/modules/mlops/api";
import { subscribeSse } from "@/modules/mlops/sse";

const STATUS: Record<string, string> = { running: "bg-up/15 text-up", done: "bg-foreground/10", failed: "bg-down/15 text-down", queued: "bg-flat/15 text-flat", processing: "bg-flat/15 text-flat", training: "bg-up/15 text-up", idle: "bg-foreground/10" };
const LABEL = { "-1": "FLAT", "0": "DOWN", "1": "UP" } as Record<string, string>;
const Chip = ({ s, pulse }: { s: string; pulse?: boolean }) => (
  <span className={cn("inline-flex items-center gap-1.5 rounded-full px-2 py-0.5 font-mono text-[11px]", STATUS[s] ?? "bg-foreground/10")}>
    {pulse ? <i className="size-1.5 animate-pulse rounded-full bg-current" /> : null}{s}
  </span>
);

/** Line chart of one metric over events; tiny SVG with two axis labels. */
function Curve({ events, metric }: { events: RunEvent[]; metric: string }) {
  const pts = events.filter((e) => typeof e.metrics[metric] === "number").map((e, i) => ({ x: e.epoch ?? e.step ?? i, y: e.metrics[metric] }));
  if (pts.length < 2) return <p className="text-sm text-muted-foreground">Chưa đủ điểm cho “{metric}”.</p>;
  const W = 600, H = 160, P = 28;
  const xs = pts.map((p) => p.x), ys = pts.map((p) => p.y);
  const [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
  const sx = (x: number) => P + ((x - x0) / (x1 - x0 || 1)) * (W - 2 * P), sy = (y: number) => H - P + ((y - y0) / (y1 - y0 || 1)) * -(H - 2 * P);
  const d = pts.map((p, i) => `${i ? "L" : "M"}${sx(p.x).toFixed(1)} ${sy(p.y).toFixed(1)}`).join(" ");
  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="h-44 w-full font-mono text-[10px]" role="img" aria-label={`Đường ${metric}`}>
      <line x1={P} x2={W - P} y1={H - P} y2={H - P} stroke="currentColor" strokeOpacity="0.2" /><line x1={P} x2={P} y1={P} y2={H - P} stroke="currentColor" strokeOpacity="0.2" />
      <text x={P} y={P - 6} fill="currentColor" opacity="0.6">{y1.toFixed(3)}</text><text x={P} y={H - 4} fill="currentColor" opacity="0.6">{y0.toFixed(3)}</text>
      <text x={W - P} y={H - 4} textAnchor="end" fill="currentColor" opacity="0.6">{metric} · epoch {x1}</text>
      <path d={d} fill="none" stroke="#3ec7d3" strokeWidth="2" strokeLinejoin="round" />
      {pts.map((p, i) => <circle key={i} cx={sx(p.x)} cy={sy(p.y)} r="2.5" fill="#3ec7d3" />)}
    </svg>
  );
}

function MetricCard({ m }: { m: Metric }) {
  return (
    <div className="rounded-xl border border-foreground/10 bg-foreground/[0.04] p-3 text-sm">
      <div className="mb-2 flex items-baseline justify-between"><b className="uppercase">{m.split}</b><span className="text-xs text-muted-foreground">n = {m.n.toLocaleString("vi-VN")}</span></div>
      {(["mcc", "macro_f1", "ic"] as const).map((k) => (
        <div key={k} className="flex justify-between font-mono text-xs"><span className="text-muted-foreground">{k}</span><span>{m3(m[k])} <span className="text-muted-foreground">{ci(m.ci[k])}</span></span></div>
      ))}
      <table className="mt-2 w-full text-center font-mono text-[11px]" aria-label="Confusion matrix">
        <thead><tr><th className="text-left font-normal text-muted-foreground">thật ↓ / dự ⟶</th>{m.confusion.labels.map((l) => <th key={l} className="font-normal text-muted-foreground">{LABEL[String(l)]}</th>)}</tr></thead>
        <tbody>{m.confusion.matrix.map((row, i) => <tr key={i}><td className="text-left text-muted-foreground">{LABEL[String(m.confusion.labels[i])]}</td>{row.map((v, j) => <td key={j} className={cn("py-0.5", i === j && "font-semibold text-up")}>{v}</td>)}</tr>)}</tbody>
      </table>
    </div>
  );
}

function RunDetail({ id, unlock }: { id: string; unlock: boolean }) {
  const q = useRun(id, unlock);
  const qc = useQueryClient();
  const [live, setLive] = useState<RunEvent[]>([]);
  const [metric, setMetric] = useState("loss");
  const running = q.data?.status === "running";
  useEffect(() => {
    if (!running) return;
    const after = q.data?.events.at(-1)?.id ?? 0;
    return subscribeSse(`/mlops/runs/${id}/stream?after=${after}`, (e) => {
      if (e.event === "run_event") setLive((l) => [...l, JSON.parse(e.data) as RunEvent]);
      else if (e.event === "run_status") void qc.invalidateQueries({ queryKey: ["mlops"] });
    });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id, running]);
  if (!q.data) return <p className="text-sm text-muted-foreground">{q.error ? errorText(q.error) : "Đang tải run…"}</p>;
  const r = q.data;
  const events = [...r.events, ...live.filter((e) => !r.events.some((x) => x.id === e.id))];
  const keys = [...new Set(events.flatMap((e) => Object.keys(e.metrics)))];
  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-baseline gap-x-3 gap-y-1">
        <h2 className="text-lg font-semibold">{r.name}</h2><Chip s={r.status} pulse={running} />
        <span className="text-xs text-muted-foreground">{r.experiment?.name} · {r.experiment?.encoder ?? "–"} · {r.machine ?? "–"} · {params(r.params_count)} tham số · VRAM {r.vram_gb ?? "–"} GB · {dur(r.train_seconds)} · bắt đầu {r.started_at ? relativeTime(r.started_at) : "–"}</span>
      </div>
      <div className="grid gap-4 lg:grid-cols-2">
        <section className="surface p-4" aria-label="Đường metric">
          <div className="mb-1 flex items-center justify-between"><h3 className="text-sm font-semibold">Đường huấn luyện</h3>
            <select value={keys.includes(metric) ? metric : keys[0] ?? ""} onChange={(e) => setMetric(e.target.value)} aria-label="Metric" className="rounded-md border border-foreground/15 bg-transparent px-2 py-1 text-xs">{keys.map((k) => <option key={k} value={k} className="text-black">{k}</option>)}</select></div>
          <Curve events={events} metric={keys.includes(metric) ? metric : keys[0] ?? "loss"} />
        </section>
        <section className="surface p-4" aria-label="Cấu hình">
          <details><summary className="cursor-pointer text-sm font-semibold">Cấu hình ({Object.keys(r.config).length} khoá)</summary><pre className="mt-2 max-h-60 overflow-auto rounded-lg bg-foreground/5 p-3 font-mono text-[11px]">{JSON.stringify(r.config, null, 2)}</pre></details>
          <h3 className="mb-1 mt-3 text-sm font-semibold">Artifacts</h3>
          {r.artifacts.length ? r.artifacts.map((a) => (
            <div key={a.id} className="flex flex-wrap items-center gap-2 border-t border-foreground/5 py-1.5 font-mono text-xs"><span>{a.filename}</span><Chip s={a.status} pulse={a.status === "processing"} /><span className="text-muted-foreground">{formatBytes(a.size)}{a.rows ? ` · ${a.rows.toLocaleString("vi-VN")} dòng` : ""}</span>{a.error ? <span className="basis-full text-down">{a.error}</span> : null}</div>
          )) : <p className="text-xs text-muted-foreground">Chưa có artifact.</p>}
        </section>
      </div>
      <section className="surface p-4" aria-label="Metrics">
        <h3 className="mb-2 text-sm font-semibold">Kết quả chấm (MCC · macro-F1 · IC, CI 95 % block bootstrap theo ngày)</h3>
        {r.metrics.length ? <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">{r.metrics.map((m) => <MetricCard key={m.split} m={m} />)}</div> : <p className="text-sm text-muted-foreground">Chưa chấm (đẩy preds_*.parquet).</p>}
      </section>
      <section className="surface p-4" aria-label="Log sự kiện">
        <h3 className="mb-2 text-sm font-semibold">Sự kiện ({events.length})</h3>
        <pre className="max-h-64 overflow-auto rounded-lg bg-foreground/5 p-3 font-mono text-[11px]">{events.slice(-50).map((e) => `${new Date(e.ts).toLocaleTimeString("vi-VN")}  ep ${e.epoch ?? "-"}  ${Object.entries(e.metrics).map(([k, v]) => `${k}=${typeof v === "number" ? v.toFixed(4) : v}`).join("  ")}${e.message ? "  " + e.message : ""}`).join("\n") || "—"}</pre>
      </section>
    </div>
  );
}

function Tokens() {
  const q = useTokens(true);
  const qc = useQueryClient();
  const [name, setName] = useState("");
  const [fresh, setFresh] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const done = () => void qc.invalidateQueries({ queryKey: ["mlops", "tokens"] });
  const create = useMutation({ mutationFn: mlopsApi.createToken, onSuccess: (t) => { setFresh(t.token); setName(""); setError(null); done(); }, onError: (e) => setError(errorText(e)) });
  const revoke = useMutation({ mutationFn: mlopsApi.revokeToken, onSuccess: done, onError: (e) => setError(errorText(e)) });
  return (
    <section className="surface p-4" aria-label="Token máy">
      <h2 className="mb-2 text-sm font-semibold">Token máy GPU</h2>
      <form className="flex gap-2" onSubmit={(e) => { e.preventDefault(); if (name.trim()) create.mutate(name.trim()); }}>
        <Input value={name} onChange={(e) => setName(e.target.value)} placeholder="Tên máy (PC1, laptop-4060…)" aria-label="Tên token" className="max-w-xs" />
        <Button type="submit" size="sm" disabled={create.isPending}>Tạo token</Button>
      </form>
      {fresh ? <div className="mt-2 rounded-lg border border-flat/40 bg-flat/10 p-3 text-xs"><b className="text-flat">Chỉ hiện một lần</b> — đặt vào <code>FINSTAR_TOKEN</code> trên máy GPU:<pre className="mt-1 select-all break-all font-mono">{fresh}</pre></div> : null}
      {error ? <p role="alert" className="mt-2 text-xs text-destructive">{error}</p> : null}
      <ul className="mt-3 divide-y divide-foreground/5 text-sm">
        {q.data?.map((t) => (
          <li key={t.id} className="flex items-center gap-3 py-1.5"><span className="font-medium">{t.name}</span><code className="text-xs text-muted-foreground">{t.prefix}…</code><span className="ml-auto text-xs text-muted-foreground">{t.revoked_at ? "đã thu hồi" : t.last_used_at ? `dùng ${relativeTime(t.last_used_at)}` : "chưa dùng"}</span>{!t.revoked_at ? <Button size="sm" variant="ghost" onClick={() => revoke.mutate(t.id)}>Thu hồi</Button> : null}</li>
        ))}
      </ul>
    </section>
  );
}

export function MlopsPage() {
  const { user } = useAuth();
  const owner = Boolean(user?.is_superuser);
  const [sp, setSp] = useSearchParams();
  const runId = sp.get("run");
  const [unlock, setUnlock] = useState(false);
  const stats = useStats(), machines = useMachines(), runs = useRuns(), lb = useLeaderboard(owner && unlock);
  const online = useMemo(() => machines.data?.filter((m) => m.online).length ?? 0, [machines.data]);
  const open = (id: string | null) => setSp(id ? { run: id } : {}, { replace: true });
  const row = (r: Run) => <button onClick={() => open(r.id)} className="font-semibold hover:underline">{r.name}</button>;

  return (
    <motion.div variants={listVariants} initial="initial" animate="animate" className="space-y-4 p-4 md:p-6">
      <PageHeader eyebrow="MLOps" title="Transformer Ops" description="Máy GPU đẩy run/metric qua API (docs/MLOPS_API.md); web trên minipc chỉ nhận và chấm." />
      <motion.div variants={itemVariants} className="flex flex-wrap items-center gap-2 text-xs">
        <span className="rounded-full bg-foreground/10 px-3 py-1">Runs: <b>{stats.data?.runs_total ?? "–"}</b></span>
        <span className="rounded-full bg-up/15 px-3 py-1 text-up">Đang chạy: <b>{stats.data?.runs_running ?? "–"}</b></span>
        <span className="rounded-full bg-foreground/10 px-3 py-1">Máy online: <b>{online}</b>/{machines.data?.length ?? 0}</span>
        {owner ? <label className="ml-auto flex items-center gap-2"><input type="checkbox" checked={unlock} onChange={(e) => setUnlock(e.target.checked)} /> Mở khoá split test</label> : null}
      </motion.div>

      {runId ? (
        <motion.section variants={itemVariants} className="space-y-3">
          <Button variant="outline" size="sm" onClick={() => open(null)}>← Tất cả run</Button>
          <RunDetail id={runId} unlock={owner && unlock} />
        </motion.section>
      ) : (
        <>
          <motion.section variants={itemVariants} aria-label="Máy GPU">
            <h2 className="mb-2 text-sm font-semibold">Máy GPU</h2>
            {machines.data?.length ? (
              <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
                {machines.data.map((m) => (
                  <div key={m.name} className="surface p-3 text-sm">
                    <div className="flex items-center gap-2"><i className={cn("size-2 rounded-full", m.online ? "bg-up" : "bg-foreground/30")} aria-hidden /><b>{m.name}</b><Chip s={m.status} pulse={m.status === "training"} /></div>
                    <div className="mt-1 text-xs text-muted-foreground">{m.gpu ?? "GPU ?"} · {m.vram_gb ?? "?"} GB</div>
                    <div className="text-xs text-muted-foreground">{m.last_heartbeat ? `heartbeat ${relativeTime(m.last_heartbeat)}` : "chưa có heartbeat"}</div>
                  </div>
                ))}
              </div>
            ) : <p className="text-sm text-muted-foreground">Chưa máy nào gửi heartbeat.</p>}
          </motion.section>

          <motion.section variants={itemVariants} className="surface overflow-x-auto p-3" aria-label="Bảng xếp hạng">
            <h2 className="mb-2 px-1 text-sm font-semibold">Bảng xếp hạng (val{owner && unlock ? " + test" : ""})</h2>
            <table className="w-full text-sm">
              <thead className="text-xs text-muted-foreground"><tr>{["Run", "Experiment", "Encoder", "Tham số", "VRAM", "Train", "MCC val ± CI", "macro-F1", "IC ± CI", "Trạng thái"].map((h, i) => <th key={h} className={cn("px-2 py-1 font-medium", i >= 3 && i <= 8 ? "text-right" : "text-left")}>{h}</th>)}</tr></thead>
              <tbody>
                {lb.data?.map((r) => (
                  <tr key={r.id} className="border-t border-foreground/5 hover:bg-foreground/5">
                    <td className="px-2 py-1.5">{row(r)}</td><td className="px-2 py-1.5 text-xs">{r.experiment?.name}{r.experiment?.direction ? ` · ${r.experiment.direction}` : ""}</td><td className="px-2 py-1.5 text-xs text-muted-foreground">{r.experiment?.encoder ?? "–"}</td>
                    <td className="px-2 py-1.5 text-right font-mono text-xs">{params(r.params_count)}</td><td className="px-2 py-1.5 text-right font-mono text-xs">{r.vram_gb ?? "–"}</td><td className="px-2 py-1.5 text-right font-mono text-xs">{dur(r.train_seconds)}</td>
                    <td className="px-2 py-1.5 text-right font-mono text-xs">{m3(r.val?.mcc)} <span className="text-muted-foreground">{ci(r.val?.ci.mcc)}</span></td><td className="px-2 py-1.5 text-right font-mono text-xs">{m3(r.val?.macro_f1)}</td><td className="px-2 py-1.5 text-right font-mono text-xs">{m3(r.val?.ic)} <span className="text-muted-foreground">{ci(r.val?.ci.ic)}</span></td>
                    <td className="px-2 py-1.5"><Chip s={r.status} pulse={r.status === "running"} /></td>
                  </tr>
                ))}
                {lb.data && !lb.data.length ? <tr><td colSpan={10} className="px-2 py-3 text-sm text-muted-foreground">Chưa có run nào.</td></tr> : null}
              </tbody>
            </table>
          </motion.section>

          <motion.section variants={itemVariants} className="surface p-4" aria-label="Runs">
            <h2 className="mb-2 text-sm font-semibold">Runs mới nhất</h2>
            <ul className="divide-y divide-foreground/5 text-sm">
              {runs.data?.slice(0, 30).map((r) => <li key={r.id} className="flex flex-wrap items-center gap-2 py-1.5">{row(r)}<Chip s={r.status} pulse={r.status === "running"} /><span className="text-xs text-muted-foreground">{r.experiment?.name} · {r.machine ?? "–"} · {relativeTime(r.created_at)}</span></li>)}
            </ul>
          </motion.section>
          {owner ? <motion.div variants={itemVariants}><Tokens /></motion.div> : null}
        </>
      )}
    </motion.div>
  );
}
