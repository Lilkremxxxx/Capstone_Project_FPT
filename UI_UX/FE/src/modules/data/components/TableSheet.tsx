import { useQuery } from "@tanstack/react-query";
import { ArrowLeft, ChevronLeft, ChevronRight, Lock, X } from "lucide-react";
import { useEffect, useState } from "react";

import { Button } from "@/components/ui/button";
import { errorText } from "@/modules/admin/components/UsersTab";
import { dataApi } from "@/modules/data/api";

const PAGE = 50;
const number = new Intl.NumberFormat("vi-VN");
const NUMERIC = /^(double|real|numeric|bigint|integer|smallint|int|float|decimal)/;

/** Plain cells table; flat fills only (no backdrop blur on big tables). */
export function ResultTable({ columns, rows, loading }: { columns: { name: string; type?: string; masked?: boolean }[]; rows: (string | null)[][]; loading?: boolean }) {
  return (
    <div className="min-h-0 flex-1 overflow-auto rounded-xl border border-foreground/10 bg-black/30" tabIndex={0} aria-label="Dữ liệu bảng">
      <table className="min-w-full border-separate border-spacing-0 font-mono text-xs">
        <thead>
          <tr>
            {columns.map((c) => (
              <th key={c.name} className={`sticky top-0 whitespace-nowrap border-b border-foreground/15 bg-[rgb(var(--solid))] px-3 py-2 font-semibold ${NUMERIC.test(c.type ?? "") ? "text-right" : "text-left"}`}>
                {c.masked ? <Lock className="mr-1 inline size-3" aria-label="đã ẩn" /> : null}
                {c.name}
                {c.type ? <span className="block font-normal text-muted-foreground">{c.type}</span> : null}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, r) => (
            <tr key={r} className="odd:bg-foreground/[0.03]">
              {row.map((cell, i) => (
                <td key={i} className={`max-w-[28rem] truncate whitespace-nowrap border-b border-foreground/5 px-3 py-1.5 tabular-nums ${NUMERIC.test(columns[i]?.type ?? "") ? "text-right" : "text-left"}`} title={cell ?? "NULL"}>
                  {cell === null ? <span className="text-muted-foreground">NULL</span> : cell}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      {loading ? <p className="p-4 text-sm text-muted-foreground">Đang tải…</p> : null}
      {!loading && rows.length === 0 ? <p className="p-4 text-sm text-muted-foreground">Không có dòng nào.</p> : null}
    </div>
  );
}

type Props = { target: { database: string; schema: string; table: string } | null; onClose: () => void };

export function TableSheet({ target, onClose }: Props) {
  const [offset, setOffset] = useState(0);
  useEffect(() => setOffset(0), [target?.database, target?.schema, target?.table]);

  const query = useQuery({
    queryKey: ["data", "rows", target, offset],
    queryFn: () => dataApi.rows(target!.database, target!.schema, target!.table, PAGE, offset),
    enabled: Boolean(target),
    retry: false,
    placeholderData: (previous) => previous,
  });
  const d = query.data;

  useEffect(() => {
    if (!target) return;
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    window.addEventListener("keydown", onKey);
    const prev = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => { window.removeEventListener("keydown", onKey); document.body.style.overflow = prev; };
  }, [target, onClose]);

  if (!target) return null;
  // A plain modal (not a drag-to-dismiss drawer): the table scrolls with touch/trackpad/mouse and the way back is explicit.
  return (
    <div className="fixed inset-0 z-50 flex items-stretch justify-center bg-slate-950/60 p-0 backdrop-blur-sm md:p-6" onMouseDown={(e) => e.target === e.currentTarget && onClose()}>
      <div role="dialog" aria-modal="true" aria-label={`${target.schema}.${target.table}`} className="glass-sheet flex min-h-0 w-full max-w-6xl flex-col gap-3 p-4 md:rounded-3xl md:p-5">
        <div className="flex items-start gap-3">
          <Button variant="outline" size="sm" onClick={onClose} className="shrink-0 gap-1 rounded-xl" autoFocus><ArrowLeft aria-hidden /> Quay lại</Button>
          <div className="min-w-0 flex-1">
            <h2 className="break-all font-mono text-base font-semibold">{target.schema}.{target.table}</h2>
            <p className="text-xs text-muted-foreground">
              {target.database}{d?.estimated_total != null ? ` · khoảng ${number.format(d.estimated_total)} dòng` : ""} · thứ tự dòng không đảm bảo
            </p>
          </div>
          <button type="button" onClick={onClose} aria-label="Đóng" className="shrink-0 rounded-lg p-2 hover:bg-foreground/10"><X className="size-5" /></button>
        </div>
        {query.error ? <p role="alert" className="rounded-xl bg-destructive/10 px-3 py-2 text-sm text-destructive">{errorText(query.error)}</p> : null}
        {d?.columns.some((c) => c.masked) ? (
          <p className="flex items-center gap-2 rounded-xl bg-foreground/10 px-3 py-2 text-xs"><Lock className="size-3.5 shrink-0" aria-hidden /> Cột nhạy cảm (mật khẩu, token, hash…) được ẩn và không rời khỏi database.</p>
        ) : null}
        <ResultTable columns={d?.columns ?? []} rows={d?.rows ?? []} loading={query.isLoading} />
        <div className="flex items-center justify-between gap-3">
          <p className="text-xs text-muted-foreground">Dòng {number.format(offset + 1)}–{number.format(offset + (d?.rows.length ?? 0))}</p>
          <div className="flex gap-2">
            <Button variant="outline" className="h-11 rounded-xl" disabled={offset === 0} onClick={() => setOffset(Math.max(0, offset - PAGE))}><ChevronLeft aria-hidden /> Trước</Button>
            <Button variant="outline" className="h-11 rounded-xl" disabled={!d || d.rows.length < PAGE} onClick={() => setOffset(offset + PAGE)}>Sau <ChevronRight aria-hidden /></Button>
          </div>
        </div>
      </div>
    </div>
  );
}
