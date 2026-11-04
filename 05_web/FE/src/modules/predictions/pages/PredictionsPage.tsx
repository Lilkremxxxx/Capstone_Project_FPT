import { useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";

import { useAuth } from "@/app/providers/AuthProvider";
import { PageHeader } from "@/components/PageHeader";
import { SimpleSelect } from "@/components/ui/select";
import { ForecastCard } from "@/modules/benchmark/components/ForecastCard";
import { useOverview } from "@/modules/market/api";
import { CandleChart, type Marker } from "@/modules/market/components/CandleChart";
import { pct, toneClass } from "@/modules/market/format";
import { confusion, GROUPS, labelText, labelTone, useGroundTruth, useGtDates, useRunPredictions, useRuns, useWindow } from "@/modules/predictions/api";

const ret = (v: number | null | undefined) => (v == null ? "–" : pct(v)); // ground truth returns are already in %

function ProbBars({ p }: { p: { p_flat: number; p_down: number; p_up: number } }) {
  const rows: [string, number, "flat" | "down" | "up"][] = [["MẠNH HƠN", p.p_up, "up"], ["NGANG", p.p_flat, "flat"], ["YẾU HƠN", p.p_down, "down"]];
  return (
    <div className="space-y-1.5">
      {rows.map(([l, v, t]) => (
        <div key={l} className="flex items-center gap-2 text-xs"><span className="w-20 text-muted-foreground">{l}</span><div className="h-2 flex-1 overflow-hidden rounded-full bg-foreground/10"><div className={`h-full bg-${t}`} style={{ width: `${Math.round(v * 100)}%` }} /></div><span className={`w-10 text-right font-mono ${toneClass[t]}`}>{Math.round(v * 100)}%</span></div>
      ))}
    </div>
  );
}

function Explain({ title, text, muted }: { title: string; text: string | null | undefined; muted?: string }) {
  return (
    <article className="surface p-4">
      <h2 className="mb-2 text-sm font-semibold">{title}</h2>
      {text ? <p className="whitespace-pre-wrap text-sm leading-relaxed">{text}</p> : <p className="text-sm text-muted-foreground">{muted ?? "Không có."}</p>}
    </article>
  );
}

export function PredictionsPage() {
  const [params, setParams] = useSearchParams();
  const { user } = useAuth();
  const ov = useOverview();
  const runs = useRuns();
  const ticker = params.get("ticker") ?? "FPT";
  const runId = params.get("run") ?? "";
  const unlock = params.get("unlock") === "1" && Boolean(user?.is_superuser);
  const dates = useGtDates(ticker, unlock ? undefined : "val");
  const latestVal = dates.data?.[0]?.date ?? "";
  const set = (k: string, v: string) => setParams((p) => { if (v) p.set(k, v); else p.delete(k); return p; }, { replace: true });
  useEffect(() => { if (!params.get("run") && runs.data?.[0]) set("run", runs.data[0].id); }, [runs.data]); // eslint-disable-line react-hooks/exhaustive-deps

  const preds = useRunPredictions(runId, ticker, unlock);
  const date = params.get("date") ?? preds.data?.[0]?.date ?? latestVal; // newest date the run scored, else newest GT
  const pred = preds.data?.find((p) => p.date === date);
  const gt = useGroundTruth(ticker, date);
  const win = useWindow(ticker, date);
  const conf = useMemo(() => confusion(preds.data ?? []), [preds.data]);
  const [open, setOpen] = useState<string | null>("news");

  const markers: Marker[] = useMemo(() => {
    if (!win.data) return [];
    const m: Marker[] = [{ time: win.data.date, position: "belowBar", shape: "arrowUp", color: "#3ec7d3", text: "dự đoán" }];
    if (win.data.horizon_end) m.push({ time: win.data.horizon_end, position: "aboveBar", shape: "circle", color: "#6a8cff", text: "+5 phiên" });
    return m;
  }, [win.data]);

  const stocks = ov.data?.stocks ?? [];
  return (
    <div className="space-y-4 p-4 md:p-6">
      <PageHeader eyebrow="Dự báo" title="Dự báo & giải thích" description="Mã so với thị trường trong 5 phiên tới (MẠNH HƠN / YẾU HƠN / NGANG, so với trung vị các mã HOSE, không phải giá tuyệt đối)." />
      {/* Phiên live mới nhất ở trên; phần dưới là kiểm định trên val (tới 30/06/2025) nên mới có ground truth để so. */}
      <ForecastCard symbol={ticker} />
      <h2 className="pt-2 text-sm font-semibold">Kiểm định trên tập val (09/01–30/06/2025): model bên trái, ground truth bên phải</h2>
      <div className="flex flex-wrap items-end gap-3">
        <SimpleSelect aria-label="Mã" value={ticker} onChange={(v) => { set("ticker", v); set("date", ""); }} options={stocks.map((s) => ({ value: s.symbol, label: s.symbol }))} className="w-28" />
        <SimpleSelect aria-label="Run" value={runId} placeholder="Ground truth" onChange={(v) => set("run", v)} options={(runs.data ?? []).map((r) => ({ value: r.id, label: `${r.name}${r.val?.mcc != null ? ` · MCC ${r.val.mcc.toFixed(3)}` : ""}` }))} className="w-64" />
        <SimpleSelect aria-label="Ngày" value={date} onChange={(v) => set("date", v)} options={(dates.data ?? []).map((d) => ({ value: d.date, label: `${d.date} · ${d.split}` }))} className="w-48" />
        {user?.is_superuser ? <label className="flex items-center gap-2 text-xs text-muted-foreground"><input type="checkbox" checked={unlock} onChange={(e) => { set("unlock", e.target.checked ? "1" : ""); set("date", ""); }} /> Mở khoá split test</label> : null}
      </div>

      <section className="grid gap-3 lg:grid-cols-[2fr_3fr]">
        <div className="surface space-y-3 p-4">
          <div className="flex flex-wrap items-baseline gap-3">
            <span className="text-2xl font-bold">{ticker}</span><span className="font-mono text-sm text-muted-foreground">{date || "–"} · {gt.data?.split ?? ""}</span>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <div className="text-[11px] uppercase tracking-wider text-muted-foreground">Model{pred ? "" : " (chưa có)"}</div>
              <div className={`text-xl font-bold ${toneClass[labelTone(pred?.pred_label)]}`}>{pred ? labelText(pred.pred_label) : "–"}</div>
              <div className="font-mono text-xs text-muted-foreground" title="Cột pred_excess của run. Server chỉ dùng thứ tự của nó để tính IC; với FinSTAR đây là điểm xếp hạng head 1 trừ 0,5, không phải lợi suất.">điểm xếp hạng {pred?.pred_excess == null ? "–" : pred.pred_excess.toFixed(3)}</div>
            </div>
            <div>
              <div className="text-[11px] uppercase tracking-wider text-muted-foreground">Thực tế</div>
              <div className={`text-xl font-bold ${toneClass[labelTone(gt.data?.label_direction)]}`}>{labelText(gt.data?.label_direction)}</div>
              <div className="font-mono text-xs text-muted-foreground">excess 5 phiên {ret(gt.data?.excess_return_5d)} · lợi suất {ret(gt.data?.forward_return_5d)}</div>
            </div>
          </div>
          {pred ? <ProbBars p={pred} /> : <p className="text-xs text-muted-foreground">Run này không có dự đoán cho mã/ngày này{unlock ? "" : " (split test đang khoá)"}.</p>}
        </div>
        <div className="surface p-3">
          <div className="h-64">{win.data?.bars.length ? <CandleChart bars={win.data.bars} interval="1D" refPrice={null} ceiling={null} floor={null} visible={46} markers={markers} className="h-full" /> : <div className="grid h-full place-items-center text-sm text-muted-foreground">Đang tải…</div>}</div>
        </div>
      </section>

      <section className="grid gap-3 lg:grid-cols-2">
        <Explain title="Lời giải thích của model" text={pred?.explanation} muted={runId ? "Run chưa có explanation cho mẫu này." : "Chọn một run."} />
        <Explain title="Ground truth (explanation_vi)" text={gt.data?.explanation_vi} muted={gt.isError ? "Không có ground truth cho ngày này." : undefined} />
      </section>

      <section className="grid gap-3 lg:grid-cols-2">
        <Explain title="Fact sheet (fact_sheet_vi)" text={gt.data?.fact_sheet_vi} />
        <article className="surface p-4">
          <h2 className="mb-2 text-sm font-semibold">Bằng chứng theo nhóm</h2>
          {GROUPS.map(([k, label]) => {
            const t = gt.data?.groups?.[k];
            return (
              <div key={k} className="border-t border-foreground/10 py-1.5">
                <button onClick={() => setOpen(open === k ? null : k)} aria-expanded={open === k} className="flex w-full items-center justify-between text-left text-sm"><span>{label}</span><span className="text-xs text-muted-foreground">{t ? `${t.length} ký tự` : "trống"} {open === k ? "▴" : "▾"}</span></button>
                {open === k && t ? <p className="mt-1 whitespace-pre-wrap text-xs leading-relaxed text-muted-foreground">{t}</p> : null}
              </div>
            );
          })}
        </article>
      </section>

      {preds.data?.length ? (
        <section className="surface p-4">
          <div className="mb-2 flex flex-wrap items-baseline justify-between gap-2"><h2 className="text-sm font-semibold">Lịch sử dự đoán {ticker} · run này</h2><span className="text-xs text-muted-foreground">{conf.n} mẫu · đúng {conf.accuracy == null ? "–" : Math.round(conf.accuracy * 100) + "%"}</span></div>
          <div className="grid gap-4 md:grid-cols-[auto_1fr]">
            <table className="text-xs"><thead><tr><th className="p-1 text-muted-foreground">thực \ dự đoán</th>{["NGANG", "YẾU HƠN", "MẠNH HƠN"].map((l) => <th key={l} className="p-1 font-mono">{l}</th>)}</tr></thead>
              <tbody>{conf.matrix.map((row, i) => <tr key={i}><th className="p-1 text-left font-mono text-muted-foreground">{["NGANG", "YẾU HƠN", "MẠNH HƠN"][i]}</th>{row.map((v, j) => <td key={j} className={`p-1 text-center font-mono ${i === j ? "text-up" : ""}`}>{v}</td>)}</tr>)}</tbody></table>
            <div className="max-h-56 overflow-y-auto">
              <table className="w-full text-xs"><thead className="text-muted-foreground"><tr><th className="p-1 text-left">Ngày</th><th className="p-1">Dự đoán</th><th className="p-1">Thực tế</th><th className="p-1 text-right">p↑/–/↓</th><th className="p-1 text-right">excess</th></tr></thead>
                <tbody>{preds.data.slice(0, 200).map((p) => <tr key={p.sample_id} className="cursor-pointer border-t border-foreground/5 hover:bg-foreground/5" onClick={() => set("date", p.date)}><td className="p-1 font-mono">{p.date}</td><td className={`p-1 text-center ${toneClass[labelTone(p.pred_label)]}`}>{labelText(p.pred_label)}</td><td className={`p-1 text-center ${toneClass[labelTone(p.label_direction)]}`}>{labelText(p.label_direction)}</td><td className="p-1 text-right font-mono text-muted-foreground">{Math.round(p.p_up * 100)}/{Math.round(p.p_flat * 100)}/{Math.round(p.p_down * 100)}</td><td className="p-1 text-right font-mono">{ret(p.excess_return_5d)}</td></tr>)}</tbody></table>
            </div>
          </div>
        </section>
      ) : null}
    </div>
  );
}
