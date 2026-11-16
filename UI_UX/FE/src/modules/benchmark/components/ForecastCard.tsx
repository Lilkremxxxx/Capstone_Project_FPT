import { Link } from "react-router-dom";

import { useCanSeeInternal } from "@/app/providers/internal";
import { cn } from "@/lib/utils";
import { ShapDrivers } from "@/modules/benchmark/components/ShapDrivers";
import { dmy, expectedResultDate, num, parseExplanation, pct, useStatus, useTicker, type Label } from "@/modules/benchmark/api";

// Head 1 so mã với trung vị 47 mã của live benchmark (không có ITA), không phải giá tuyệt đối (live benchmark PROTOCOL §8, 28/10/2026).
const REL: Record<Label, { name: string; bar: string; chip: string }> = {
  UP: { name: "MẠNH HƠN THỊ TRƯỜNG", bar: "bg-up", chip: "bg-up/15 text-up" },
  FLAT: { name: "NGANG THỊ TRƯỜNG", bar: "bg-flat", chip: "bg-flat/15 text-flat" },
  DOWN: { name: "YẾU HƠN THỊ TRƯỜNG", bar: "bg-down", chip: "bg-down/15 text-down" },
};

/** Dự báo FinSTAR (head 1 + head 2) cho một mã ở phiên `session` (mặc định: phiên live benchmark niêm phong gần nhất). */
export function ForecastCard({ symbol, session: pinned }: { symbol: string; session?: string | null }) {
  const canSeeInternal = useCanSeeInternal();
  const status = useStatus();
  const session = pinned ?? status.data?.last ?? null;
  const q = useTicker(session, symbol);
  const d = q.data;
  const note = status.isError ? "Không đọc được dữ liệu dự báo."
    : status.isLoading || q.isLoading ? "Đang tải…"
    : `Chưa có dự báo FinSTAR cho ${symbol}${session ? ` ở phiên ${dmy(session)}` : ""}.`;

  return (
    <section className="surface space-y-3 p-4" aria-label={`Dự báo FinSTAR ${symbol}`}>
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <h2 className="text-sm font-semibold">Dự báo FinSTAR · 5 phiên sau {session ? dmy(session) : "…"}</h2>
        <Link to="/app/benchmark" className="text-xs text-muted-foreground underline">Xem benchmark</Link>
      </div>
      {!d?.team_label || !session ? <p className="text-sm text-muted-foreground">{note}</p> : (
        <>
          <div className="flex flex-wrap items-center gap-2">
            <span className={cn("rounded-full px-3 py-1 text-sm font-semibold", REL[d.team_label].chip)}>{REL[d.team_label].name}</span>
            <span className="text-xs text-muted-foreground">so với trung vị 47 mã, không phải giá tuyệt đối · {d.outcome
              ? <>kết quả thật: <b className={REL[d.outcome].chip.split(" ")[1]}>{REL[d.outcome].name.toLowerCase()}</b> (excess {num(d.excess_pct)}%) {d.team_label === d.outcome ? "✓ đúng" : "✗ sai"}</>
              : `có kết quả khoảng ${expectedResultDate(session)}`}</span>
          </div>
          {(["UP", "FLAT", "DOWN"] as const).map((k) => {
            const v = { UP: d.team_p_up, FLAT: d.team_p_flat, DOWN: d.team_p_down }[k];
            return (
              <div key={k} className="flex items-center gap-2 text-xs">
                <span className="w-40 text-muted-foreground">{REL[k].name.toLowerCase()}</span>
                <div className="h-2 flex-1 rounded bg-foreground/10"><div className={cn("h-2 rounded", REL[k].bar)} style={{ width: `${Math.round((v ?? 0) * 100)}%` }} /></div>
                <span className="w-12 text-right font-mono">{pct(v)}</span>
              </div>
            );
          })}
          <ShapDrivers d={d} />
          {/* React escapes the text; whitespace-pre-wrap keeps the line breaks. */}
          {d.team_explanation?.trim()
            ? <div className="space-y-1 text-sm">{parseExplanation(d.team_explanation).map((s, i) => <p key={i} className="whitespace-pre-wrap">{s.head ? <b>{s.head} </b> : null}{s.body}</p>)}</div>
            : <p className="text-sm text-muted-foreground">Chưa có lời giải thích.</p>}
          <p className="text-[11px] text-muted-foreground">{canSeeInternal ? "Head 1: MHQc (LightGBM 5 kỳ hạn) · Head 2: Qwen2.5-1.5B LoRA" : "Dự báo: model của nhóm · Lời giải thích: model ngôn ngữ của nhóm"} · lập sau phiên {dmy(session)}, trước giờ mở cửa phiên kế tiếp. Không phải khuyến nghị đầu tư.</p>
        </>
      )}
    </section>
  );
}
