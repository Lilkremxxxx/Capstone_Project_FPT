import { animate } from "framer-motion";
import { type RefObject, useEffect, useMemo, useRef, useState } from "react";

import { cn } from "@/lib/utils";
import { firstDay, stepStats } from "@/modules/data/kg/galaxy";
import { createGalaxy, type Engine, type GalaxyInput, GLOW, pairKey, type Snap } from "@/modules/data/kg/galaxyEngine";
import { type KgGraph, TYPES, viDate } from "@/modules/data/kg/model";
import { resolveTour, type TourPlan } from "@/modules/data/kg/tour";

// 3D "universe" tab (lazy chunk). Scene: galaxyEngine.ts. In-frame overlays ported from Nam's kg_galaxy.html: brand,
// back pill, "VN48" hub, typed summary column, "Tổng quan" overlay, "Thực thể" list, bottom toolbar (zoom, reset, spin,
// full screen, play through time, glow / edge sliders). Node and relation details open the page's own panels.

// full view belongs to the page (GraphView): its full screen stage also holds the details panel
export type GalaxyProps = GalaxyInput & { label: string; steps: string[]; onTime: (t: string) => void; full?: boolean; onFull?: () => void; explain?: boolean };
type Panel = null | "home" | "entities";

const fmt = (n: number) => n.toLocaleString("vi-VN");
const pill = "rounded-full border border-white/15 bg-zinc-900/65 px-3 text-[12px] font-medium text-zinc-200 backdrop-blur hover:bg-white/10";

export default function GalaxyCanvas(props: GalaxyProps) {
  const wrap = useRef<HTMLDivElement>(null);
  const host = useRef<HTMLDivElement>(null);
  const labels = useRef<HTMLDivElement>(null);
  const tip = useRef<HTMLDivElement>(null);
  const hub = useRef<HTMLButtonElement>(null);
  const fps = useRef<HTMLSpanElement>(null);
  const engine = useRef<Engine | null>(null);
  const live = useRef(props);
  live.current = props;
  const [version, setVersion] = useState(0);
  const [sector, setSector] = useState<string | null>(null);
  const [spinning, setSpinning] = useState(false);
  const [panel, setPanel] = useState<Panel>(null);
  const [briefOpen, setBriefOpen] = useState(true);
  const [cfg, setCfg] = useState(false);
  const [glow, setGlow] = useState(GLOW);
  const [edgeA, setEdgeA] = useState(0.07);
  const [playing, setPlaying] = useState(false);
  const [coarse] = useState(() => window.matchMedia("(pointer: coarse)").matches);
  const [narrow, setNarrow] = useState(false); // phone-width frame: one-row toolbar without full screen / settings
  const [tour, setTour] = useState<number | null>(null); // index of the tour stop shown
  const [tourAuto, setTourAuto] = useState(true);
  const [title, setTitle] = useState(false); // title card while the full view intro plays
  const pendingTour = useRef(false);
  const { graph, t, focus, pair, reducedMotion, steps, onTime, onNode, onPair, onEmpty } = props;
  const N = graph.nodes;
  const plan = useMemo(() => resolveTour(graph), [graph]);

  useEffect(() => {
    let eng: Engine;
    try {
      eng = createGalaxy(wrap.current!, host.current!, labels.current!, tip.current!, live, {
        hub: hub.current!,
        fps: fps.current!,
        onChange: () => setVersion((v) => v + 1),
        onSector: setSector,
        onSpin: setSpinning,
      });
    } catch {
      live.current.onFail(); // no WebGL / shader failure: the page falls back to 2D
      return;
    }
    engine.current = eng;
    setBriefOpen(true); // shown with "Giải thích"; its × folds it until the next time the explanation opens
    setNarrow(wrap.current!.clientWidth < 520);
    return () => {
      eng.dispose();
      engine.current = null;
    };
  }, []);
  useEffect(() => engine.current?.setData(props.ext), [props.ext]);
  useEffect(() => {
    if (props.explain) setBriefOpen(true); // each time "Giải thích" opens, the summary is back
  }, [props.explain]);
  useEffect(() => engine.current?.restyle(), [props.t, props.types, props.focus, props.pair, props.reducedMotion]);

  // play through time: drives the page's own date (slider + URL state), one month every 350 ms
  useEffect(() => {
    if (!playing) return;
    const id = window.setInterval(() => {
      const i = steps.indexOf(live.current.t);
      if (i < 0 || i >= steps.length - 1) setPlaying(false);
      else onTime(steps[i + 1]);
    }, 350);
    return () => window.clearInterval(id);
  }, [playing, steps, onTime]);

  // full view entry: intro glide + title card; a tour asked from the page frame starts once the intro is done
  useEffect(() => {
    if (!props.full) return;
    engine.current?.intro();
    setPanel(null);
    if (reducedMotion) {
      if (pendingTour.current) setTour(0);
      pendingTour.current = false;
      return;
    }
    setTitle(true);
    const a = window.setTimeout(() => setTitle(false), 3200);
    const b = window.setTimeout(() => {
      if (pendingTour.current) setTour(0);
      pendingTour.current = false;
    }, 3600);
    return () => {
      window.clearTimeout(a);
      window.clearTimeout(b);
    };
  }, [props.full, reducedMotion]);

  // tour: each stop picks its relation (the page opens its evidence) at its date; `from` -> `t` shows the change
  useEffect(() => {
    if (tour === null) return;
    const s = plan[tour], p = live.current;
    if (!s) {
      setTour(null);
      p.onEmpty();
      p.onTime(p.graph.meta.updated);
      engine.current?.home();
      return;
    }
    setPlaying(false);
    setPanel(null);
    p.onEmpty();
    p.onPair(pairKey(s.i, s.j));
    const end = s.t ?? p.graph.meta.updated;
    p.onTime(s.from ?? end);
    if (!s.from) return;
    const id = window.setTimeout(() => live.current.onTime(end), 2200);
    return () => window.clearTimeout(id);
  }, [tour, plan]);
  useEffect(() => {
    if (tour === null || !tourAuto) return;
    const id = window.setTimeout(() => setTour((k) => (k === null ? null : k + 1)), 11000);
    return () => window.clearTimeout(id);
  }, [tour, tourAuto]);
  // the page already fills the content area, so the tour starts in place (⛶ still gives browser full screen)
  const startTour = () => {
    setTourAuto(true);
    setTour(0);
  };
  const endTour = () => {
    setTour(null);
    onEmpty();
    onTime(graph.meta.updated);
    engine.current?.home();
  };

  // "/" = entity list, Esc = close / leave the sector (as in Nam's page)
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const typing = e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement;
      if (e.key === "/" && !typing) {
        e.preventDefault();
        setPanel("entities");
      }
      if (e.key === "Escape") {
        setPanel(null);
        engine.current?.focusSector(null);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  const snap = useMemo<Snap | null>(() => (version ? engine.current?.snap() ?? null : null), [version]);
  const focused = focus !== null || Boolean(pair) || Boolean(sector);
  const back = sector ? graph.sectors[sector] : focus !== null ? (N[focus].t48 ? graph.sectors[N[focus].sector ?? ""] ?? "quay lại" : "quay lại") : pair ? "quay lại" : null;
  const btn = cn("grid place-items-center rounded-lg text-zinc-300 hover:bg-white/10", coarse ? (narrow ? "h-11 min-w-10" : "h-11 min-w-11") : "h-7 min-w-7");

  return (
    <div ref={wrap} className="relative h-full w-full touch-none select-none overflow-hidden bg-black text-zinc-100" role="region" aria-label={props.label}>
      <div ref={host} className="absolute inset-0" />
      <div ref={labels} className={cn("pointer-events-none absolute inset-0 z-[4] overflow-hidden transition-opacity duration-700 [&>button]:pointer-events-auto", title && "opacity-0")} />
      <div ref={tip} aria-hidden className={cn(pill, "pointer-events-none absolute z-[9] hidden max-w-[min(28rem,80%)] truncate py-1")} />

      {/* brand / back */}
      {back ? (
        <button type="button" className={cn(pill, "absolute left-3 top-3 z-[7] truncate", narrow && "max-w-[42%]", coarse ? "h-11" : "h-8")} onClick={() => {
          if (sector) engine.current?.focusSector(null);
          else onEmpty();
          engine.current?.home();
        }}>
          ← {back}
        </button>
      ) : (
        <div className="absolute left-4 top-3 z-[6] leading-tight">
          <b className="block text-xs font-semibold">FinSTAR-KG</b>
          <small className="text-[10px] text-zinc-400 max-sm:hidden">Đồ thị tri thức · <span ref={fps}>–</span> khung/giây</small>
        </div>
      )}
      <button type="button" className={cn(pill, "absolute left-1/2 top-3 z-[6] -translate-x-1/2", coarse ? "h-11" : "h-8")} onClick={() => setPanel(panel === "home" ? null : "home")} aria-expanded={panel === "home"}>
        Tổng quan
      </button>
      <button type="button" className={cn(pill, "absolute right-3 top-3 z-[6]", coarse ? "h-11" : "h-8")} onClick={() => setPanel(panel === "entities" ? null : "entities")} aria-expanded={panel === "entities"}>
        Thực thể
      </button>
      <button ref={hub} type="button" className={cn(pill, "absolute z-[5] -translate-x-1/2", coarse ? "h-11" : "h-8")} onClick={() => setPanel("home")} aria-label="VN48: mở tổng quan">
        VN48
      </button>

      {/* the summary column is part of "Giải thích" (page button): hidden by default */}
      {snap && props.explain && !narrow && !focused && panel === null && tour === null && !title && briefOpen ? (
        <Brief graph={graph} snap={snap} t={t} ext={props.ext} reducedMotion={reducedMotion} onClose={() => setBriefOpen(false)} onHome={() => setPanel("home")} onEntities={() => setPanel("entities")} />
      ) : null}

      {snap && panel === "home" ? (
        <Home
          graph={graph}
          snap={snap}
          t={t}
          steps={steps}
          reducedMotion={reducedMotion}
          onClose={() => setPanel(null)}
          onNode={(i) => { setPanel(null); onNode(i); }}
          onPair={(k) => { setPanel(null); onPair(k); }}
          onSector={(g) => { setPanel(null); engine.current?.focusSector(g); }}
        />
      ) : null}
      {snap && panel === "entities" ? <Entities graph={graph} snap={snap} t={t} onClose={() => setPanel(null)} onNode={onNode} /> : null}

      {title && snap ? <TitleCard graph={graph} snap={snap} t={t} /> : null}
      {playing && snap ? (
        <div aria-hidden className="pointer-events-none absolute left-1/2 top-14 z-[6] -translate-x-1/2 text-center [text-shadow:0_0_12px_#000]">
          <div className="font-mono text-4xl font-semibold tabular-nums text-white/90 sm:text-5xl">{t.slice(5, 7)}/{t.slice(0, 4)}</div>
          <div className="mt-1 text-xs text-zinc-300">{fmt(snap.shown)} bằng chứng · {fmt(snap.links.length)} quan hệ đang hiệu lực</div>
        </div>
      ) : null}
      {tour !== null && plan[tour] ? (
        <TourCard
          key={tour}
          stop={plan[tour]}
          k={tour}
          total={plan.length}
          n={graph.edges[plan[tour].edge].n}
          auto={tourAuto}
          reducedMotion={reducedMotion}
          onPrev={() => setTour(Math.max(0, tour - 1))}
          onNext={() => setTour(tour + 1)}
          onAuto={() => setTourAuto(!tourAuto)}
          onClose={endTour}
        />
      ) : null}

      {/* toolbar (Nam's): zoom, reset, spin, full screen | play, date, settings */}
      {cfg ? (
        <div className={cn(pill, "absolute bottom-16 left-1/2 z-[6] flex -translate-x-1/2 flex-wrap gap-4 rounded-2xl px-4 py-3")}>
          <label className="flex items-center gap-2 text-[11px] text-zinc-400">
            Phát sáng
            <input type="range" min={0} max={2} step={0.05} value={glow} className="w-28" onChange={(e) => { setGlow(+e.target.value); engine.current?.setGlow(+e.target.value); }} />
          </label>
          <label className="flex items-center gap-2 text-[11px] text-zinc-400">
            Độ đậm cạnh
            <input type="range" min={0} max={0.4} step={0.01} value={edgeA} className="w-28" onChange={(e) => { setEdgeA(+e.target.value); engine.current?.setEdges(+e.target.value); }} />
          </label>
        </div>
      ) : null}
      <div role="toolbar" aria-label="Điều khiển không gian 3D" className="absolute bottom-3 left-1/2 z-[6] flex max-w-[calc(100%-1rem)] -translate-x-1/2 flex-nowrap items-center justify-center gap-px rounded-xl border border-white/10 bg-zinc-900/60 px-1.5 py-0.5 text-sm opacity-80 backdrop-blur transition-opacity hover:opacity-100">
        <button type="button" className={btn} aria-label="Thu nhỏ" onClick={() => engine.current?.zoom(1.25)}>−</button>
        <button type="button" className={btn} aria-label="Phóng to" onClick={() => engine.current?.zoom(0.8)}>+</button>
        <button type="button" className={btn} aria-label="Về toàn cảnh" onClick={() => engine.current?.home()}>⟲</button>
        {reducedMotion ? null : (
          <button type="button" className={btn} aria-label={spinning ? "Dừng xoay" : "Xoay"} aria-pressed={spinning} onClick={() => engine.current?.spin()}>{spinning ? "⏸" : "↻"}</button>
        )}
        {props.onFull && !narrow ? (
          <button type="button" className={btn} aria-label={props.full ? "Thoát toàn màn hình" : "Toàn màn hình"} aria-pressed={props.full} onClick={props.onFull}>⛶</button>
        ) : null}
        <span aria-hidden className="mx-1 h-3.5 w-px bg-white/15" />
        <button
          type="button"
          className={btn}
          aria-label={playing ? "Dừng chạy theo thời gian" : "Chạy đồ thị theo thời gian"}
          aria-pressed={playing}
          onClick={() => {
            if (!playing && steps.indexOf(t) >= steps.length - 1) onTime(steps[0]);
            setPlaying(!playing);
          }}
        >
          {playing ? "⏸" : "▶"}
        </button>
        <span className="whitespace-nowrap px-1 font-mono text-[10.5px] text-zinc-400">{viDate(t)}</span>
        {plan.length && !narrow ? (
          <button type="button" className={cn(btn, "px-1.5 text-[11px] font-semibold text-amber-200")} aria-label={tour === null ? "Bắt đầu tour các câu chuyện" : "Dừng tour"} aria-pressed={tour !== null} onClick={() => (tour === null ? startTour() : endTour())}>
            ✦ Tour
          </button>
        ) : null}
        {narrow ? null : <button type="button" className={btn} aria-label="Phát sáng, độ đậm cạnh" aria-expanded={cfg} onClick={() => setCfg(!cfg)}>⚙</button>}
      </div>
    </div>
  );
}

// ------------------------------------------------------------------------------------------------ overlays

/** One-shot entrance for an overlay: fade + slight scale, written straight to the element (no React state per frame). */
function useEntrance(ref: RefObject<HTMLElement | null>, still: boolean) {
  useEffect(() => {
    if (!ref.current || still) return;
    const a = animate(ref.current, { opacity: [0, 1], scale: [0.97, 1] }, { duration: 0.25, ease: "easeOut" });
    return () => a.stop();
  }, [ref, still]);
}

function TitleCard({ graph, snap, t }: { graph: KgGraph; snap: Snap; t: string }) {
  const box = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!box.current) return;
    const a = animate(box.current, { opacity: [0, 1, 1, 0], scale: [0.96, 1, 1, 1.02] }, { duration: 3.2, times: [0, 0.2, 0.75, 1], ease: "easeInOut" });
    return () => a.stop();
  }, []);
  const outside = [...snap.nodes].filter((i) => !graph.nodes[i].t48).length;
  return (
    <div ref={box} aria-hidden className="pointer-events-none absolute inset-0 z-[8] grid place-items-center opacity-0">
      <div className="text-center [text-shadow:0_0_18px_#000]">
        <div className="text-[11px] uppercase tracking-[0.35em] text-zinc-400">Đồ thị tri thức</div>
        <div className="mt-1 text-4xl font-semibold tracking-[0.12em] text-white sm:text-6xl">FinSTAR-KG</div>
        <div className="mt-3 text-sm text-zinc-300">48 mã · {fmt(outside)} thực thể ngoài sàn · {fmt(snap.shown)} bằng chứng · {graph.meta.range[0].slice(0, 4)}–{t.slice(0, 4)}</div>
      </div>
    </div>
  );
}

function TourCard({ stop, k, total, n, auto, reducedMotion, onPrev, onNext, onAuto, onClose }: {
  stop: TourPlan; k: number; total: number; n: number; auto: boolean; reducedMotion: boolean;
  onPrev: () => void; onNext: () => void; onAuto: () => void; onClose: () => void;
}) {
  const box = useRef<HTMLElement>(null), bar = useRef<HTMLDivElement>(null);
  useEntrance(box, reducedMotion); // writes transform: the card is centred with margins, not a translate
  useEffect(() => {
    if (!bar.current || !auto) return;
    const a = animate(bar.current, { scaleX: [0, 1] }, { duration: 11, ease: "linear" }); // same 11 s as the auto step
    return () => a.stop();
  }, [auto]);
  const b = "grid size-8 place-items-center rounded-full text-zinc-300 hover:bg-white/10 disabled:opacity-30";
  return (
    <section ref={box} aria-live="polite" aria-label="Tour" className="absolute inset-x-0 bottom-14 z-[7] mx-auto w-[min(34rem,calc(100%-1.5rem))] overflow-hidden rounded-2xl border border-white/15 bg-zinc-900/80 px-4 pb-2 pt-3 text-zinc-100 backdrop-blur-xl">
      <div className="text-[10px] font-semibold uppercase tracking-wider" style={{ color: TYPES[stop.type].color }}>
        Câu chuyện {k + 1}/{total} · {TYPES[stop.type].label} · {fmt(n)} bằng chứng
      </div>
      <h3 className="mt-0.5 text-base font-semibold">{stop.title}</h3>
      <p className="mt-1 text-[13px] leading-snug text-zinc-300">{stop.text}</p>
      <div className="mt-2 flex items-center gap-1">
        <button type="button" className={b} aria-label="Câu chuyện trước" disabled={k === 0} onClick={onPrev}>‹</button>
        <button type="button" className={b} aria-label={auto ? "Dừng tự chuyển" : "Tự chuyển"} aria-pressed={auto} onClick={onAuto}>{auto ? "⏸" : "▶"}</button>
        <button type="button" className={b} aria-label={k + 1 < total ? "Câu chuyện sau" : "Kết thúc tour"} onClick={onNext}>›</button>
        <span className="ml-1 text-[11px] text-zinc-500">Bằng chứng ở khung chi tiết</span>
        <button type="button" className={cn(b, "ml-auto")} aria-label="Thoát tour" onClick={onClose}>×</button>
      </div>
      {auto ? <div ref={bar} className="absolute inset-x-0 bottom-0 h-0.5 origin-left bg-white/40" /> : null}
    </section>
  );
}

function sectorEvidence(graph: KgGraph, snap: Snap) {
  const m = new Map<string, number>();
  for (let k = 0; k < snap.shown; k++) {
    const s = graph.nodes[snap.anchor[k]].sector;
    if (s) m.set(s, (m.get(s) ?? 0) + 1);
  }
  return [...m.entries()].sort((a, b) => b[1] - a[1]);
}
const evText = (graph: KgGraph, d: { edge: number; mech?: string }) => {
  const e = graph.edges[d.edge], nm = (i: number) => (graph.nodes[i].t48 ? graph.nodes[i].id : graph.nodes[i].label);
  return `${nm(e.s)}–${nm(e.t)} ${TYPES[e.type].label.toLowerCase()}: ${d.mech ?? "BCTC, chưa kiểm"}`;
};

function Brief({ graph, snap, t, ext, reducedMotion, onClose, onHome, onEntities }: {
  graph: KgGraph; snap: Snap; t: string; ext: boolean; reducedMotion: boolean; onClose: () => void; onHome: () => void; onEntities: () => void;
}) {
  const N = graph.nodes, E = graph.edges;
  const month = t.slice(0, 7), monthName = `tháng ${+t.slice(5, 7)}/${t.slice(0, 4)}`;
  const outside = [...snap.nodes].filter((i) => !N[i].t48).length;
  const [topSec, topN] = sectorEvidence(graph, snap)[0] ?? ["", 0];
  const top = [...snap.deg.entries()].filter(([i]) => N[i].t48).sort((a, b) => b[1] - a[1])[0];
  const shownDust = snap.dust.slice(0, snap.shown);
  const fresh = shownDust.filter((d) => d.d.slice(0, 7) === month).length;
  const newRel = snap.links.filter((i) => firstDay(E[i]).slice(0, 7) === month).length;
  const weekday = new Date().toLocaleDateString("vi-VN", { weekday: "long" }).toLowerCase();
  const text = `Từ ${viDate(graph.meta.range[0])} đến ${viDate(t)}, ${fmt(snap.shown)} bằng chứng từ tin tức, báo cáo thường niên${ext ? " và BCTC" : ""} nối 48 mã với ${outside} thực thể ngoài sàn. `
    + `${graph.sectors[topSec] ?? "—"} có nhiều bằng chứng nhất (${fmt(topN)}); ${top ? N[top[0]].id : "—"} là ngôi sao bận rộn nhất với ${top?.[1] ?? 0} quan hệ đang hiệu lực. `
    + (fresh ? `${monthName[0].toUpperCase()}${monthName.slice(1)} có thêm ${fresh} bằng chứng và ${newRel} quan hệ mới.` : `${monthName[0].toUpperCase()}${monthName.slice(1)} chưa có gì mới.`);
  const [typed, setTyped] = useState(reducedMotion ? text.length : 0);
  const box = useRef<HTMLElement>(null);
  useEntrance(box, reducedMotion);
  useEffect(() => {
    if (reducedMotion) return setTyped(text.length);
    setTyped(0);
    const id = window.setInterval(() => setTyped((n) => (n + 3 >= text.length ? (window.clearInterval(id), text.length) : n + 3)), 16);
    return () => window.clearInterval(id);
  }, [text, reducedMotion]);
  return (
    <section ref={box} aria-label="Tóm tắt" className="absolute left-5 top-14 z-[5] w-[min(300px,calc(100%-2.5rem))] origin-top-left">
      <div className="flex items-start justify-between gap-2">
        <h2 className="text-xl font-semibold tracking-tight">Chúc một ngày {weekday} vui vẻ.</h2>
        <button type="button" onClick={onClose} aria-label="Thu gọn tóm tắt" className="grid size-8 shrink-0 place-items-center rounded-full text-zinc-400 hover:bg-white/10">×</button>
      </div>
      <p className="mb-3 mt-1 text-[10px] text-zinc-400">Đồ thị tới ngày {viDate(t)} · đóng băng {viDate(graph.meta.frozen)}</p>
      <p className="mb-4 min-h-[7.5rem] text-xs leading-relaxed text-zinc-300" aria-live="off">
        {text.slice(0, typed)}
        {typed < text.length ? <span className="ml-px inline-block h-3 w-px animate-pulse bg-zinc-300 align-[-2px]" /> : null}
        <span className="sr-only">{text}</span>
      </p>
      <h4 className="mb-2 text-[9px] font-semibold tracking-[0.12em] text-zinc-400">BẰNG CHỨNG MỚI NHẤT</h4>
      {shownDust.slice(-4).reverse().map((d, k) => (
        <div key={k} className="mb-1.5 grid grid-cols-[40px_1fr] gap-2 text-[11px] text-zinc-300">
          <b className="font-medium text-amber-500">{d.d.slice(8, 10)}/{d.d.slice(5, 7)}</b>
          <span>{evText(graph, d)}</span>
        </div>
      ))}
      <div className="mt-3 flex flex-wrap gap-x-4 gap-y-1 text-[11px] text-teal-300">
        <button type="button" onClick={onHome}>{newRel} quan hệ mới →</button>
        <button type="button" onClick={onEntities}>{outside} thực thể ngoài sàn →</button>
        <button type="button" onClick={onHome}>{fmt(snap.shown)} bằng chứng →</button>
      </div>
    </section>
  );
}

function Spark({ vals, color }: { vals: number[]; color: string }) {
  const w = 120, h = 26, mx = Math.max(1, ...vals), bw = w / Math.max(1, vals.length);
  return (
    <svg width="100%" height={h} viewBox={`0 0 ${w} ${h}`} preserveAspectRatio="none" aria-hidden>
      {vals.map((v, i) => <rect key={i} x={i * bw + 0.5} y={h - (v / mx) * h} width={Math.max(0.5, bw - 1)} height={(v / mx) * h} fill={color} opacity={0.35 + 0.65 * (i / vals.length)} />)}
    </svg>
  );
}

function Bar({ label, v, mx, color, onClick }: { label: string; v: number; mx: number; color: string; onClick: () => void }) {
  return (
    <button type="button" onClick={onClick} className="block w-full py-1 text-left hover:bg-white/[0.03]">
      <span className="flex justify-between text-[10.5px]"><b className="truncate font-medium">{label}</b><span className="text-zinc-400">{fmt(v)}</span></span>
      <span className="mt-1 block h-[3px] rounded bg-white/[0.06]"><span className="block h-[3px] rounded" style={{ width: `${(100 * v) / Math.max(1, mx)}%`, background: color }} /></span>
    </button>
  );
}

function Home({ graph, snap, t, steps, reducedMotion, onClose, onNode, onPair, onSector }: {
  graph: KgGraph; snap: Snap; t: string; steps: string[]; reducedMotion: boolean; onClose: () => void; onNode: (i: number) => void; onPair: (k: string) => void; onSector: (g: string) => void;
}) {
  const box = useRef<HTMLDivElement>(null);
  useEntrance(box, reducedMotion);
  const N = graph.nodes, E = graph.edges;
  const stats = useMemo(() => stepStats(graph, snap.edges, snap.dust, steps), [graph, snap.edges, snap.dust, steps]);
  const [q, setQ] = useState("");
  const i = Math.max(0, steps.findIndex((s) => s >= t));
  const s = stats[i], prev = stats[Math.max(0, i - 1)], last12 = stats.slice(Math.max(0, i - 11), i + 1), last24 = stats.slice(Math.max(0, i - 23), i + 1);
  const month = t.slice(0, 7), shownDust = snap.dust.slice(0, snap.shown);
  const outside = [...snap.nodes].filter((k) => !N[k].t48).length;
  const touched = new Set(shownDust.filter((d) => d.d.slice(0, 7) === month).map((d) => d.edge));
  const touchedActive = snap.links.filter((e) => touched.has(e)).length;
  const secEv = sectorEvidence(graph, snap);
  const topT = [...snap.deg.entries()].filter(([k]) => N[k].t48).sort((a, b) => b[1] - a[1]).slice(0, 7);
  const mx24 = Math.max(1, ...last24.map((x) => x.ev));
  const newest = [...snap.links].sort((a, b) => (firstDay(E[a]) < firstDay(E[b]) ? 1 : -1)).slice(0, 6);
  const nm = (k: number) => (N[k].t48 ? N[k].id : N[k].label);
  const itemsUntil = (e: number) => (E[e].nd ?? []).filter(([d]) => d <= t).length + E[e].on.filter(([a]) => a <= t).length * Number(E[e].src.some((x) => x.startsWith("bctc")));
  // search: names and the short mechanism only, never quoted article text (T-059)
  const s2 = q.trim().toLowerCase();
  const ents = s2.length < 2 ? [] : snap.nodesSet.filter((k) => N[k].label.toLowerCase().includes(s2) || N[k].id.toLowerCase() === s2).slice(0, 6);
  const evs = s2.length < 2 ? [] : shownDust.filter((d) => d.mech?.toLowerCase().includes(s2)).slice(-8).reverse();
  const card = (c: string, value: number, label: string, sub: string, badge: string, vals: number[]) => (
    <div className="relative rounded-xl border border-l-2 border-white/[0.09] bg-white/[0.025] px-3 pb-1.5 pt-2.5" style={{ borderLeftColor: c }}>
      <span className="absolute right-2.5 top-2.5 rounded-md border px-1.5 text-[9.5px] opacity-85" style={{ color: c, borderColor: c }}>{badge}</span>
      <b className="text-[22px] font-semibold">{fmt(value)}</b>
      <div className="text-[11px] text-zinc-300">{label}</div>
      <div className="text-[10px] text-zinc-400">{sub}</div>
      <Spark vals={vals} color={c} />
    </div>
  );
  const pk = (e: number) => pairKey(E[e].s, E[e].t);
  return (
    <div className="absolute inset-0 z-[8] grid place-items-center bg-black/25 p-2" onClick={(e) => e.target === e.currentTarget && onClose()}>
      <div ref={box} role="dialog" aria-label="Tổng quan" className="max-h-[92%] w-[min(980px,100%)] overflow-auto rounded-2xl border border-white/10 bg-zinc-900/90 px-4 py-4 backdrop-blur-xl">
        <header className="mb-3 flex items-center gap-2.5">
          <h2 className="text-[17px] font-semibold">Tổng quan</h2>
          <span className="rounded-md bg-white/[0.06] px-2 py-0.5 text-[10px] text-zinc-400">{viDate(t)}</span>
          <button type="button" onClick={onClose} aria-label="Đóng" className="ml-auto grid size-8 place-items-center rounded-full border border-white/10 text-zinc-400">×</button>
        </header>
        <input value={q} onChange={(e) => setQ(e.target.value)} aria-label="Tìm mã, thực thể, bằng chứng" placeholder="Tìm mã, thực thể và bằng chứng…" className="w-full rounded-xl border border-white/15 bg-white/[0.04] px-3 py-2 text-xs outline-none" autoFocus />
        {ents.length || evs.length ? (
          <div className="mt-1.5 max-h-56 overflow-auto">
            {ents.map((k) => <button key={k} type="button" onClick={() => onNode(k)} className="block w-full border-b border-white/[0.09] py-1.5 text-left text-[11px]">{N[k].label}<small className="block text-[9.5px] text-zinc-400">{N[k].t48 ? `niêm yết · ${graph.sectors[N[k].sector ?? ""] ?? ""}` : "thực thể ngoài sàn"}</small></button>)}
            {evs.map((d, k) => <button key={`e${k}`} type="button" onClick={() => onPair(pk(d.edge))} className="block w-full border-b border-white/[0.09] py-1.5 text-left text-[11px]">{d.mech}<small className="block text-[9.5px] text-zinc-400">{viDate(d.d)} · {nm(E[d.edge].s)}–{nm(E[d.edge].t)} {TYPES[E[d.edge].type].label.toLowerCase()}</small></button>)}
          </div>
        ) : null}
        <div className="my-3 grid grid-cols-2 gap-2.5 lg:grid-cols-4">
          {card("#f97316", s.ents, "Thực thể", `có quan hệ đang hiệu lực · ${outside} ngoài 48 mã`, `${s.ents - prev.ents >= 0 ? "+" : ""}${s.ents - prev.ents} mới`, last12.map((x) => x.ents))}
          {card("#22c55e", snap.shown, "Bằng chứng", "bài báo + trang báo cáo thường niên (+ kỳ BCTC)", `${(snap.shown / 48).toFixed(1)} / mã`, last12.map((x) => x.ev))}
          {card("#3b82f6", snap.links.length, "Quan hệ", "đang hiệu lực (cặp × loại)", `${(snap.links.length / 48).toFixed(1)} / mã`, last12.map((x) => x.rel))}
          {card("#a855f7", touchedActive, "Cập nhật tháng này", `quan hệ có bằng chứng trong ${+month.slice(5)}/${month.slice(0, 4)}`, `${snap.links.length ? Math.round((100 * touchedActive) / snap.links.length) : 0}%`, last12.map((x) => x.ev))}
        </div>
        <div className="grid gap-2.5 md:grid-cols-[1.25fr_1fr_1fr]">
          <div className="rounded-xl border border-white/[0.09] bg-white/[0.025] px-3 py-2.5">
            <h5 className="text-[11.5px] font-semibold"><i className="mr-1.5 inline-block size-[7px] rounded-full bg-purple-500" />Bằng chứng mới</h5>
            <p className="mb-2 mt-0.5 text-[10px] text-zinc-400">Theo tháng, 24 tháng gần nhất</p>
            <svg width="100%" height="150" viewBox="0 0 240 150" preserveAspectRatio="none" role="img" aria-label="Số bằng chứng theo tháng">
              {last24.map((x, k) => <rect key={x.t} x={k * 10 + 1} y={140 - (x.ev / mx24) * 130} width="8" height={(x.ev / mx24) * 130} fill="#a855f7"><title>{x.t.slice(0, 7)}: {x.ev}</title></rect>)}
              <text x="0" y="149" fill="#777" fontSize="8">{last24[0]?.t.slice(0, 7)}</text>
              <text x="240" y="149" fill="#777" fontSize="8" textAnchor="end">{month}</text>
            </svg>
          </div>
          <div className="rounded-xl border border-white/[0.09] bg-white/[0.025] px-3 py-2.5">
            <h5 className="text-[11.5px] font-semibold"><i className="mr-1.5 inline-block size-[7px] rounded-full bg-green-500" />Bằng chứng theo ngành</h5>
            <p className="mb-2 mt-0.5 text-[10px] text-zinc-400">Bấm để bay tới ngành</p>
            {secEv.slice(0, 7).map(([g, v]) => <Bar key={g} label={graph.sectors[g] ?? g} v={v} mx={secEv[0][1]} color="#22c55e" onClick={() => onSector(g)} />)}
          </div>
          <div className="rounded-xl border border-white/[0.09] bg-white/[0.025] px-3 py-2.5">
            <h5 className="text-[11.5px] font-semibold"><i className="mr-1.5 inline-block size-[7px] rounded-full bg-blue-500" />Mã nhiều quan hệ nhất</h5>
            <p className="mb-2 mt-0.5 text-[10px] text-zinc-400">Quan hệ đang hiệu lực · bấm để mở</p>
            {topT.map(([k, v]) => <Bar key={k} label={N[k].id} v={v} mx={topT[0][1]} color="#3b82f6" onClick={() => onNode(k)} />)}
          </div>
        </div>
        <div className="mt-2.5 grid gap-2.5 md:grid-cols-2">
          <div className="rounded-xl border border-white/[0.09] bg-white/[0.025] px-3 py-2.5">
            <h5 className="text-[9.5px] font-semibold tracking-[0.1em] text-zinc-400">BẰNG CHỨNG GẦN ĐÂY</h5>
            {shownDust.slice(-6).reverse().map((d, k) => (
              <button key={k} type="button" onClick={() => onPair(pk(d.edge))} className="block w-full border-b border-white/[0.09] py-1.5 text-left text-[11px]">
                {evText(graph, d)}
                <small className="mt-0.5 block text-[9.5px] text-zinc-400">{viDate(d.d)} · {d.mech ? "tin tức / báo cáo thường niên" : "BCTC"}</small>
              </button>
            ))}
          </div>
          <div className="rounded-xl border border-white/[0.09] bg-white/[0.025] px-3 py-2.5">
            <h5 className="text-[9.5px] font-semibold tracking-[0.1em] text-zinc-400">QUAN HỆ MỚI NHẤT</h5>
            {newest.map((e) => (
              <button key={e} type="button" onClick={() => onPair(pk(e))} className="block w-full border-b border-white/[0.09] py-1.5 text-left text-[11px]">
                {nm(E[e].s)} — {TYPES[E[e].type].label.toLowerCase()} — {nm(E[e].t)}
                <small className="mt-0.5 block text-[9.5px] text-zinc-400">bằng chứng đầu tiên {viDate(firstDay(E[e]))} · {itemsUntil(e)} mục</small>
              </button>
            ))}
          </div>
        </div>
        <p className="mt-2.5 text-[10px] text-zinc-400">
          Mỗi ngôi sao mờ là một bằng chứng, đặt quanh mã niêm yết mà nó nói tới; các kỳ BCTC liên tiếp gộp thành một sao. Hố đen ("VN48") chỉ để trang trí.
          Quan hệ trích từ tin tức và báo cáo thường niên (LLM, đã chấm) và từ thuyết minh BCTC (chưa kiểm), đúng theo thời điểm, đóng băng {viDate(graph.meta.frozen)}.
        </p>
      </div>
    </div>
  );
}

function Entities({ graph, snap, t, onClose, onNode }: { graph: KgGraph; snap: Snap; t: string; onClose: () => void; onNode: (i: number) => void }) {
  const N = graph.nodes;
  const [q, setQ] = useState("");
  const s = q.trim().toLowerCase();
  const list = [...snap.nodes]
    .filter((i) => !s || N[i].label.toLowerCase().includes(s) || N[i].id.toLowerCase().includes(s))
    .sort((a, b) => Number(Boolean(N[b].t48)) - Number(Boolean(N[a].t48)) || (snap.deg.get(b) ?? 0) - (snap.deg.get(a) ?? 0));
  return (
    <aside aria-label="Thực thể" className="absolute bottom-16 right-3 top-14 z-[7] flex w-[min(360px,calc(100%-1.5rem))] flex-col rounded-xl border border-white/10 bg-zinc-900/90 p-3 backdrop-blur-xl">
      <div className="flex items-center">
        <h3 className="text-[17px] font-semibold">Thực thể</h3>
        <button type="button" onClick={onClose} aria-label="Đóng" className="ml-auto grid size-8 place-items-center rounded-full text-zinc-400 hover:bg-white/10">×</button>
      </div>
      <p className="mb-2 text-[11px] text-zinc-400">{snap.nodes.size} có quan hệ đang hiệu lực ngày {viDate(t)}</p>
      <input value={q} onChange={(e) => setQ(e.target.value)} aria-label="Tìm thực thể" placeholder="Tìm thực thể (phím /)" className="mb-1 w-full rounded-xl border border-white/15 bg-white/[0.04] px-3 py-2 text-xs outline-none" autoFocus />
      <div className="min-h-0 flex-1 overflow-auto">
        {list.map((i) => (
          <button key={i} type="button" onClick={() => onNode(i)} className="flex w-full justify-between gap-2 border-b border-white/[0.09] px-1 py-1.5 text-left text-xs hover:bg-white/[0.04]">
            <b className="truncate font-medium">{N[i].t48 ? N[i].id : N[i].label}</b>
            <span className="shrink-0 text-[11px] text-zinc-400">{N[i].t48 ? graph.sectors[N[i].sector ?? ""] ?? "" : "ngoài sàn"} · {snap.deg.get(i) ?? 0}</span>
          </button>
        ))}
      </div>
    </aside>
  );
}
