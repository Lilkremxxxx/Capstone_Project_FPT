import { motion } from "framer-motion";

import { PageHeader } from "@/components/PageHeader";
import { itemVariants, listVariants } from "@/design/motion";
import { cn, formatBytes, relativeTime } from "@/lib/utils";
import { errorText } from "@/modules/admin/components/UsersTab";
import { backupHealth, freshnessTone, usePipelineStatus } from "@/modules/pipeline/api";

const TONE = { up: "bg-up/15 text-up", flat: "bg-flat/15 text-flat", down: "bg-down/15 text-down" } as const;
const dt = (iso: string | null) => (iso ? new Date(iso).toLocaleString("vi-VN", { hour: "2-digit", minute: "2-digit", day: "2-digit", month: "2-digit" }) : "–");

export function PipelinePage() {
  const q = usePipelineStatus();
  const d = q.data;
  const latest = d?.runs[0];

  return (
    <motion.div variants={listVariants} initial="initial" animate="animate" className="space-y-4 p-4 md:p-6">
      <PageHeader eyebrow="Pipeline" title="Pipeline dữ liệu" description="finstar/daily.py · timer auto-crawl · backup fin_cap · chỉ đọc" />
      {q.error ? <p role="alert" className="rounded-xl bg-destructive/10 px-3 py-2 text-sm text-destructive">{errorText(q.error)}</p> : null}
      {!d ? <div className="surface h-24 animate-pulse" aria-hidden /> : null}

      {latest ? (
        <motion.section variants={itemVariants} className={cn("rounded-2xl border px-4 py-3 text-sm", latest.ok ? "border-up/30 bg-up/10" : "border-down/30 bg-down/10")} aria-label="Lần chạy gần nhất">
          <span className={cn("font-semibold", latest.ok ? "text-up" : "text-down")}>{latest.ok ? "✓ Lần chạy gần nhất OK" : `✗ Lỗi ở bước ${latest.failed_step ?? "?"}`}</span>
          <span className="text-muted-foreground"> · bắt đầu {dt(latest.started)} · {latest.steps.length} bước · {latest.seconds}s{latest.log ? ` · ${latest.log}` : ""}</span>
        </motion.section>
      ) : null}

      {d ? (
        <div className="grid gap-4 lg:grid-cols-2">
          <motion.section variants={itemVariants} className="surface p-4" aria-label="Độ tươi dữ liệu">
            <h2 className="mb-2 text-sm font-semibold">Độ tươi dữ liệu</h2>
            <table className="w-full text-sm">
              <tbody>
                {d.freshness.map((f) => (
                  <tr key={f.table} className="border-t border-foreground/5">
                    <td className="py-1.5 font-mono text-xs">{f.table}</td>
                    <td className="py-1.5 text-right"><span className={cn("rounded-full px-2 py-0.5 font-mono text-xs", TONE[freshnessTone(f.latest, d.now)])}>{f.error ? "lỗi" : f.latest ? `${f.latest.slice(0, 10)} · ${relativeTime(f.latest.length === 10 ? f.latest + "T00:00:00+07:00" : f.latest)}` : "trống"}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </motion.section>

          <motion.section variants={itemVariants} className="surface p-4" aria-label="Timer">
            <h2 className="mb-2 text-sm font-semibold">Timer systemd (auto-crawl)</h2>
            {d.timers.length ? (
              <table className="w-full text-sm">
                <thead className="text-xs text-muted-foreground"><tr><th className="text-left font-medium">Unit</th><th className="text-right font-medium">Tiếp theo</th><th className="text-right font-medium">Lần cuối</th></tr></thead>
                <tbody>
                  {d.timers.map((t) => (
                    <tr key={t.unit} className="border-t border-foreground/5"><td className="py-1.5 font-mono text-xs">{t.unit}</td><td className="py-1.5 text-right font-mono text-xs">{t.next ? `${dt(t.next)} · ${relativeTime(t.next)}` : "–"}</td><td className="py-1.5 text-right font-mono text-xs text-muted-foreground">{t.last ? relativeTime(t.last) : "–"}</td></tr>
                  ))}
                </tbody>
              </table>
            ) : <p className="text-sm text-muted-foreground">Không đọc được timer.</p>}
          </motion.section>

          <motion.section variants={itemVariants} className="surface p-4" aria-label="Backup">
            {(() => {
              const b = d.backups, health = backupHealth(b, d.now);
              return (
                <>
                  <div className="mb-1 flex flex-wrap items-baseline gap-2">
                    <h2 className="text-sm font-semibold">Backup fin_cap</h2>
                    <span className={cn("rounded-full px-2 py-0.5 text-[11px] font-medium", health === "ok" ? "bg-up/15 text-up" : "bg-down/15 text-down")}>
                      {health === "ok" ? "OK" : health === "late" ? `Trễ > ${b.stale_hours} giờ` : "Chưa có bản nào"}
                    </span>
                    <span className="text-xs text-muted-foreground">lần tốt gần nhất {relativeTime(b.last_ok)}</span>
                  </div>
                  <p className="mb-2 text-xs text-muted-foreground">
                    {b.schedule ? <>cron <code className="font-mono">{b.schedule}</code> · </> : null}{b.count} bản · {formatBytes(b.total_size)} · giữ 7 ngày · <code className="break-all font-mono">{b.script}</code>
                  </p>
                  {b.last_fail && (!b.last_ok || b.last_fail.time > b.last_ok) ? <p className="mb-2 rounded-lg bg-down/10 px-2 py-1 text-xs text-down">Lỗi gần nhất {dt(b.last_fail.time)}: {b.last_fail.message}</p> : null}
                  <ul className="divide-y divide-foreground/5 text-xs">
                    {b.history.slice(0, 6).map((h, i) => (
                      <li key={i} className="flex flex-wrap justify-between gap-x-2 py-1.5 font-mono">
                        <span><span className={cn("mr-2 font-semibold", h.status === "OK" ? "text-up" : h.status === "FAIL" ? "text-down" : "text-flat")}>{h.status}</span>{h.name ?? h.message?.slice(0, 40)}</span>
                        <span className="text-muted-foreground">{h.size ?? ""} {h.duration ? `· ${h.duration}` : ""} · {dt(h.time)}</span>
                      </li>
                    ))}
                  </ul>
                  <details className="mt-2 text-xs text-muted-foreground">
                    <summary className="cursor-pointer">Backup của app (finstar_app) và cách khôi phục</summary>
                    <p className="mt-1">{b.app.count} bản · {formatBytes(b.app.total_size)} · <code className="break-all font-mono">{b.app.dir}</code>{b.app.latest[0] ? ` · mới nhất ${relativeTime(b.app.latest[0].mtime)}` : ""}</p>
                    <pre className="mt-1 overflow-x-auto rounded-lg bg-black/30 p-2 font-mono text-[11px]">{`pg_restore -h HOST -U USER -d <db_đích> --clean --if-exists ${b.latest[0]?.name ?? "fin_cap_XXXX.dump"}\n# một bảng: thêm -n <schema> -t <bảng>`}</pre>
                  </details>
                </>
              );
            })()}
          </motion.section>

          <motion.section variants={itemVariants} className="surface p-4" aria-label="Lịch sử chạy">
            <h2 className="mb-2 text-sm font-semibold">Lịch sử chạy ({d.runs.length})</h2>
            <ul className="space-y-2">
              {d.runs.map((r, i) => (
                <li key={i} className="rounded-xl border border-foreground/10 bg-foreground/[0.04] p-2.5">
                  <div className="flex flex-wrap items-baseline gap-x-2 text-xs"><span className={cn("font-semibold", r.ok ? "text-up" : "text-down")}>{r.ok ? "OK" : `Lỗi: ${r.failed_step ?? "?"}`}</span><span className="font-mono text-muted-foreground">{dt(r.started)} · {r.seconds}s</span></div>
                  <div className="mt-1.5 flex flex-wrap gap-1">
                    {r.steps.map((s) => (
                      <span key={s.name} title={`rc=${s.rc ?? "?"}`} className={cn("rounded-md px-1.5 py-0.5 font-mono text-[10px]", s.ok ? "bg-up/15 text-up" : "bg-down/15 text-down")}>{s.name} {s.seconds != null ? `${s.seconds}s` : ""}</span>
                    ))}
                  </div>
                </li>
              ))}
            </ul>
          </motion.section>
        </div>
      ) : null}
    </motion.div>
  );
}
