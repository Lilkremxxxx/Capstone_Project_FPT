import { useQuery } from "@tanstack/react-query";
import { ArrowLeft, ChevronDown, ExternalLink, Info, Maximize2, Search, SlidersHorizontal, X } from "lucide-react";
import { type FormEvent, lazy, type ReactNode, Suspense, useEffect, useMemo, useRef, useState } from "react";
import { useSearchParams } from "react-router-dom";

import { Button } from "@/components/ui/button";
import { Drawer, DrawerContent, DrawerDescription, DrawerTitle } from "@/components/ui/drawer";
import { Slider } from "@/components/ui/slider";
import { Switch } from "@/components/ui/switch";
import { usePreferences } from "@/app/providers/PreferencesProvider";
import { useMediaQuery } from "@/design/useMediaQuery";
import { cn } from "@/lib/utils";
import { errorText } from "@/modules/admin/components/UsersTab";
import { safeUrl } from "@/lib/utils";
import { dataApi } from "@/modules/data/api";
import { type DrawEdge, type DrawNode, GraphCanvas, type Scene } from "@/modules/data/components/GraphCanvas";
import { graded } from "@/modules/data/kg/galaxy";
import {
  CONF_LABEL,
  EXTERNAL_COLOR,
  type Evidence,
  type Hop,
  isOn,
  type KgEdge,
  type KgGraph,
  links48,
  monthSteps,
  pairs48,
  type RelType,
  SECTOR_COLOR,
  sinceAt,
  SOURCE_LABEL,
  TYPE_ORDER,
  TYPES,
  viDate,
} from "@/modules/data/kg/model";

// The 3D "universe" (port of Nam's kg_galaxy.html) is its own chunk: only fetched when 3D mode mounts.
const GalaxyCanvas = lazy(() => import("@/modules/data/components/GalaxyCanvas"));

let webgl: boolean | null = null;
/** Can this browser make a WebGL context? Checked once; the probe context is released right away. */
function webglOk(): boolean {
  if (webgl === null) {
    try {
      const gl = document.createElement("canvas").getContext("webgl2") ?? document.createElement("canvas").getContext("webgl");
      webgl = Boolean(gl);
      gl?.getExtension("WEBGL_lose_context")?.loseContext();
    } catch {
      webgl = false;
    }
  }
  return webgl;
}

/** Page "Đồ thị quan hệ" (/app/graph, lazy chunk). Data: GET /data/kg/graph, evidence per edge on demand. */
export default function GraphView() {
  const graph = useQuery({ queryKey: ["data", "kg", "graph"], queryFn: dataApi.kgGraph, staleTime: 10 * 60_000, retry: false });
  if (graph.error) return <p role="alert" className="m-4 rounded-xl bg-destructive/10 px-3 py-2 text-sm text-destructive">{errorText(graph.error)}</p>;
  if (!graph.data) return <div className={cn(PAGE_H, "animate-pulse bg-black")} role="status" aria-label="Đang tải đồ thị" />;
  return <Explorer graph={graph.data} />;
}

// The page fills the app's content area (sidebar / tab bar stay, no page scroll): 100dvh minus the shell padding, and on
// phones minus the room the shell keeps for the floating tab bar (pb-28).
const PAGE_H = "h-[calc(100dvh-8.5rem)] md:h-[calc(100dvh-1.5rem)] lg:h-[calc(100dvh-2rem)]";

function toggleFullscreen(el: HTMLElement | null) {
  if (document.fullscreenElement) void document.exitFullscreen();
  else void el?.requestFullscreen().catch(() => undefined);
}

const pairKey = (a: number, b: number) => (a < b ? `${a}-${b}` : `${b}-${a}`);
const splitKey = (k: string) => k.split("-").map(Number) as [number, number];
const srcText = (srcs: Iterable<string>) => [...new Set([...srcs].map((s) => (s.startsWith("bctc") ? "BCTC" : SOURCE_LABEL[s] ?? s)))].join(", ");

function Explorer({ graph }: { graph: KgGraph }) {
  const { nodes, meta } = graph;
  const [params, setParams] = useSearchParams();
  const steps = useMemo(() => monthSteps(meta.range[0], meta.updated), [meta]);
  const byId = useMemo(() => new Map(nodes.map((n, i) => [n.id, i])), [nodes]);
  const phone = !useMediaQuery("(min-width: 768px)");

  const [t, setT] = useState(() => {
    const p = params.get("t");
    return p && /^\d{4}-\d{2}-\d{2}$/.test(p) && p >= steps[0] && p <= meta.updated ? p : meta.updated;
  });
  const [types, setTypes] = useState<Set<RelType>>(() => new Set(TYPE_ORDER));
  const [focus, setFocus] = useState<number | null>(() => byId.get(params.get("focus") ?? "") ?? byId.get((params.get("focus") ?? "").toUpperCase()) ?? null);
  const [showExt, setShowExt] = useState(() => params.get("ext") === "1" || (focus !== null && !nodes[focus].t48));
  const [pair, setPair] = useState<[number, number] | null>(null);
  // "Giải thích" (summary column + details panel) lives inside the frame and starts hidden; picking a star does not open
  // it, a dot on the button says there is something new to read. Phones open it as the bottom sheet.
  const [explain, setExplain] = useState(false);
  const [fresh, setFresh] = useState(false);
  const [more, setMore] = useState(false); // phone: date / type / mode / BCTC controls
  const [filters, setFilters] = useState(false);
  const [query, setQuery] = useState("");
  const [notFound, setNotFound] = useState(false);
  // 3D is the default on every device; 2D when asked (?mode=2d) or when WebGL is missing / the context is lost
  const [mode, setMode] = useState<"3d" | "2d">(() => (params.get("mode") === "2d" || !webglOk() ? "2d" : "3d"));
  const [fellBack, setFellBack] = useState(false);
  // full view: the stage (graph + details) goes browser full screen. The top layer also escapes the page's
  // transformed / blurred ancestors, which would trap a position: fixed overlay.
  const stage = useRef<HTMLDivElement>(null);
  const [full, setFull] = useState(false);
  const canFull = typeof document !== "undefined" && document.fullscreenEnabled;
  const toggleFull = () => toggleFullscreen(stage.current);
  useEffect(() => {
    const onChange = () => setFull(document.fullscreenElement === stage.current);
    const onKey = (e: KeyboardEvent) => {
      const typing = e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement;
      if ((e.key === "f" || e.key === "F") && !typing && !e.ctrlKey && !e.metaKey && !e.altKey && document.fullscreenEnabled) {
        e.preventDefault();
        toggleFullscreen(stage.current);
      }
    };
    document.addEventListener("fullscreenchange", onChange);
    window.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("fullscreenchange", onChange);
      window.removeEventListener("keydown", onKey);
    };
  }, []);
  const inGalaxy = useMemo(() => {
    const s = new Set<number>();
    for (const e of graph.edges) if (graded(e)) s.add(e.s).add(e.t);
    return s;
  }, [graph]);

  const sync = (patch: Record<string, string | null>) =>
    setParams((prev) => {
      for (const [k, v] of Object.entries(patch)) {
        if (v === null) prev.delete(k);
        else prev.set(k, v);
      }
      return prev;
    }, { replace: true });

  const active = useMemo(() => graph.edges.filter((e) => types.has(e.type) && isOn(e, t)), [graph, types, t]);
  const links = useMemo(() => links48(nodes, active), [nodes, active]);
  const shown = useMemo(() => (showExt ? active : active.filter((e) => nodes[e.s].t48 && nodes[e.t].t48)), [active, nodes, showExt]);
  const near = useMemo(() => {
    if (focus === null) return pair ? new Set(pair) : null;
    const s = new Set([focus]);
    for (const e of shown) {
      if (e.s === focus) s.add(e.t);
      if (e.t === focus) s.add(e.s);
    }
    if (nodes[focus].t48)
      for (const k of links.via.keys()) {
        const [a, b] = splitKey(k);
        if (a === focus) s.add(b);
        if (b === focus) s.add(a);
      }
    return s;
  }, [focus, pair, shown, links, nodes]);

  // Graph motion follows only the in-app "Giảm chuyển động" setting, not the OS query: this user's Windows has animations off
  // but wants the galaxy to move; the in-app toggle and the ⏸ button still stop it. Same rule for the 2D canvas.
  const reducedMotion = usePreferences().prefs.reduce_motion;
  const scene = useMemo<Scene>(() => {
    const deg = new Map<number, number>();
    for (const e of shown) for (const i of [e.s, e.t]) deg.set(i, (deg.get(i) ?? 0) + 1);
    const draw = new Map<number, DrawNode>();
    nodes.forEach((n, i) => {
      if (!n.t48 && !deg.has(i)) return;
      const d = deg.get(i) ?? 0;
      draw.set(i, {
        x: n.p[0],
        y: n.p[1],
        r: n.t48 ? 5 + Math.sqrt(d) * 1.3 : 2.5 + Math.sqrt(d) * 0.5,
        color: n.t48 ? SECTOR_COLOR[n.sector ?? ""] ?? EXTERNAL_COLOR : EXTERNAL_COLOR,
        label: n.t48 ? n.id : n.label,
        ticker: Boolean(n.t48),
        dim: near ? !near.has(i) : false,
        label_on: Boolean(n.t48) || (focus !== null && (near?.has(i) ?? false)),
      });
    });
    const fan = new Map<string, number>();
    const hot = pair ? pairKey(...pair) : null;
    const edges: DrawEdge[] = shown.map((e) => {
      const k = pairKey(e.s, e.t), j = fan.get(k) ?? 0;
      fan.set(k, j + 1);
      const lit = near ? near.has(e.s) && near.has(e.t) && (focus === null || e.s === focus || e.t === focus || !nodes[e.s].t48 || !nodes[e.t].t48) : true;
      return { a: e.s, b: e.t, color: TYPES[e.type].color, dashed: e.conf !== "nam", dim: !lit, bend: j ? Math.ceil(j / 2) * (j % 2 ? 1 : -1) : 0, pair: k, bold: k === hot || (Boolean(near) && lit && focus !== null) };
    });
    if (focus !== null && nodes[focus].t48 && !showExt)
      for (const k of links.via.keys()) {
        const [a, b] = splitKey(k);
        if ((a === focus || b === focus) && !links.direct.has(k)) edges.push({ a, b, color: EXTERNAL_COLOR, dashed: true, dim: false, bend: 0, pair: k, bold: false });
      }
    const fit = near ? [...near].filter((i) => draw.has(i)) : [...draw.keys()];
    return { nodes: draw, edges, fit, fitKey: `${focus}:${showExt}`, selected: focus };
  }, [shown, nodes, near, focus, pair, links, showExt]);

  const openDetails = () => setFresh(true);
  const toggleExplain = (v = !explain) => {
    setExplain(v);
    if (v) setFresh(false);
  };
  const selectNode = (i: number) => {
    setFocus(i);
    setPair(null);
    if (!nodes[i].t48 && !(mode === "3d" && inGalaxy.has(i))) setShowExt(true); // 3D already shows news/BCTN entities
    sync({ focus: nodes[i].id });
    openDetails();
  };
  const selectPair = (k: string) => {
    setPair(splitKey(k));
    openDetails();
  };
  const clear = () => {
    setFocus(null);
    setPair(null);
    sync({ focus: null });
  };
  const search = (ev: FormEvent) => {
    ev.preventDefault();
    const s = query.trim().toLowerCase();
    if (!s) return;
    let i = byId.get(s.toUpperCase()) ?? nodes.findIndex((n) => n.label.toLowerCase() === s);
    if (i < 0) i = nodes.findIndex((n) => n.label.toLowerCase().includes(s));
    setNotFound(i < 0);
    if (i >= 0) selectNode(i);
  };
  const stepIndex = Math.max(0, steps.findIndex((s) => s >= t));
  const dateSlider = (
    <>
      <span className="shrink-0 text-xs text-muted-foreground">Ngày xem</span>
      <Slider
        aria-label="Ngày xem"
        min={0}
        max={steps.length - 1}
        step={1}
        value={[stepIndex]}
        onValueChange={([v]) => setT(steps[v])}
        onValueCommit={([v]) => sync({ t: steps[v] === meta.updated ? null : steps[v] })}
        className="min-w-0 flex-1"
      />
      <output aria-label="Ngày xem" className="w-[5.5rem] shrink-0 text-right font-mono text-sm tabular-nums">{viDate(t)}</output>
    </>
  );

  const details = pair ? (
    <PairPanel graph={graph} a={pair[0]} b={pair[1]} t={t} via={links.via.get(pairKey(...pair)) ?? []} onBack={() => setPair(null)} onPair={selectPair} onNode={selectNode} />
  ) : focus !== null ? (
    <NodePanel graph={graph} i={focus} t={t} active={active} links={links} onPair={selectPair} />
  ) : (
    <Overview graph={graph} t={t} active={active} onNode={selectNode} />
  );

  const toMode = (m: "3d" | "2d") => {
    setMode(m);
    sync({ mode: m === "2d" ? "2d" : null });
  };
  const canvas =
    mode === "3d" ? (
      <Suspense fallback={<div className="h-full w-full animate-pulse bg-black" role="status" aria-label="Đang tải không gian 3D" />}>
        <GalaxyCanvas
          graph={graph}
          t={t}
          types={types}
          ext={showExt}
          focus={focus}
          pair={pair}
          reducedMotion={reducedMotion}
          steps={steps}
          onTime={setT}
          full={full}
          onFull={canFull ? toggleFull : undefined}
          explain={explain && !phone}
          label={`Không gian 3D các quan hệ ngày ${viDate(t)}${focus !== null ? `, đang xem ${nodes[focus].label}` : ""}. Bấm "Giải thích" để xem chi tiết.`}
          onNode={selectNode}
          onPair={selectPair}
          onEmpty={clear}
          onFail={() => {
            setFellBack(true);
            toMode("2d");
          }}
        />
      </Suspense>
    ) : (
      <GraphCanvas
        scene={scene}
        reducedMotion={reducedMotion}
        label={`Đồ thị quan hệ ngày ${viDate(t)}: ${scene.nodes.size} nút, ${shown.length} cạnh${focus !== null ? `, đang xem ${nodes[focus].label}` : ""}. Bấm "Giải thích" để xem chi tiết.`}
        onNode={selectNode}
        onPair={selectPair}
        onEmpty={clear}
      />
    );

  const chip = "h-9 rounded-xl border border-white/15 bg-white/[0.06] px-3 text-xs text-zinc-200 hover:bg-white/10";
  const modeSwitch = (
    <div className="flex h-9 overflow-hidden rounded-xl border border-white/15" role="group" aria-label="Kiểu xem">
      {(["3d", "2d"] as const).map((m) => (
        <button
          key={m}
          type="button"
          aria-pressed={mode === m}
          disabled={m === "3d" && !webglOk()}
          onClick={() => toMode(m)}
          className={cn("min-w-10 px-2.5 text-xs font-medium transition-colors disabled:opacity-40", mode === m ? "bg-white/15 text-white" : "text-zinc-300 hover:bg-white/10")}
        >
          {m.toUpperCase()}
        </button>
      ))}
    </div>
  );
  const bctc = (
    <label className={cn(chip, "flex cursor-pointer items-center gap-2")}>
      <Switch
        checked={showExt}
        onCheckedChange={(v) => { setShowExt(v); sync({ ext: v ? "1" : null }); }}
        aria-label={mode === "3d" ? "Thêm công ty chỉ có trong BCTC" : "Hiện thực thể ngoài 48 mã"}
      />
      {mode === "3d" ? "BCTC" : "Ngoài 48 mã"}
    </label>
  );
  const typeButton = (
    <button type="button" className={cn(chip, "inline-flex items-center gap-1.5")} aria-expanded={filters} onClick={() => setFilters(!filters)}>
      <SlidersHorizontal className="size-3.5" aria-hidden /> Loại · {types.size}/{TYPE_ORDER.length}
      <ChevronDown aria-hidden className={cn("size-3.5 transition-transform", filters && "rotate-180")} />
    </button>
  );
  const explanation = (
    <div className="space-y-3">
      <Legend graph={graph} />
      {details}
    </div>
  );

  return (
    <div className={PAGE_H}>
      {/* One black frame filling the content area; ⛶ / F turns the same stage into browser full screen. */}
      <div ref={stage} className="dark relative flex h-full flex-col overflow-hidden bg-black text-foreground">
        <section aria-label="Điều khiển đồ thị" className="relative z-30 shrink-0 border-b border-white/10 bg-black/85 px-3 py-2 pr-20">
          <div className="flex items-center gap-1.5">
            <form onSubmit={search} role="search" className="flex min-w-0 flex-1 gap-1.5 md:max-w-64">
              <input
                value={query}
                onChange={(e) => { setQuery(e.target.value); setNotFound(false); }}
                list="kg-entities"
                aria-label="Tìm mã hoặc công ty"
                placeholder="Tìm mã (VIC) hoặc công ty…"
                className="h-9 min-w-0 flex-1 rounded-xl border border-white/15 bg-white/[0.06] px-3 text-xs text-white outline-none placeholder:text-zinc-500 focus-visible:ring-2 focus-visible:ring-ring"
              />
              <datalist id="kg-entities">
                {nodes.map((n) => <option key={n.id} value={n.t48 ? n.id : n.label} />)}
              </datalist>
              <button type="submit" className={cn(chip, "grid w-9 place-items-center px-0")} aria-label="Tìm"><Search className="size-4" /></button>
            </form>
            {phone ? (
              <button type="button" className={cn(chip, "inline-flex items-center gap-1.5")} aria-expanded={more} onClick={() => setMore(!more)}>
                <SlidersHorizontal className="size-3.5" aria-hidden /> Bộ lọc
              </button>
            ) : (
              <>
                <div className="flex min-w-40 max-w-80 flex-1 items-center gap-2 px-1 text-zinc-200">{dateSlider}</div>
                {typeButton}
                {modeSwitch}
                {bctc}
              </>
            )}
            <button
              type="button"
              className={cn(chip, "relative inline-flex items-center gap-1.5", explain && "border-white/40 bg-white/15 text-white")}
              aria-pressed={explain}
              aria-label={fresh && !explain ? "Giải thích (có thông tin mới)" : "Giải thích"}
              onClick={() => toggleExplain()}
            >
              <Info className="size-3.5" aria-hidden />
              <span className="max-sm:sr-only">Giải thích</span>
              {fresh && !explain ? <span aria-hidden className="absolute -right-1 -top-1 size-2.5 rounded-full bg-amber-400 ring-2 ring-black" /> : null}
            </button>
            {canFull && !phone ? (
              <button type="button" className={cn(chip, "grid w-9 place-items-center px-0")} aria-label={full ? "Thoát toàn màn hình" : "Toàn màn hình (phím F)"} aria-pressed={full} onClick={toggleFull}>
                <Maximize2 className="size-3.5" />
              </button>
            ) : null}
            {focus !== null && !phone ? (
              <button type="button" className={cn(chip, "inline-flex items-center gap-1")} onClick={clear}><X className="size-3.5" aria-hidden /> {nodes[focus].t48 ? nodes[focus].id : "Bỏ chọn"}</button>
            ) : null}
          </div>
          {notFound || fellBack ? (
            <p role="status" className="mt-1 text-xs text-amber-300">
              {notFound ? `Không tìm thấy “${query}”. ` : ""}
              {fellBack ? "Thiết bị không chạy được 3D, đã chuyển sang 2D." : ""}
            </p>
          ) : null}
          {/* drop-downs float over the graph, so opening them never resizes the 3D scene */}
          {phone && more ? (
            <div className="absolute inset-x-3 top-full z-40 mt-1 space-y-2 rounded-2xl border border-white/10 bg-black/90 p-3 text-zinc-200">
              <div className="flex items-center gap-2">{dateSlider}</div>
              <div className="flex flex-wrap items-center gap-1.5">{typeButton}{modeSwitch}{bctc}</div>
              {focus !== null ? <button type="button" className={cn(chip, "inline-flex items-center gap-1")} onClick={clear}><X className="size-3.5" aria-hidden /> Bỏ chọn {nodes[focus].t48 ? nodes[focus].id : ""}</button> : null}
            </div>
          ) : null}
          {filters ? (
            <div className={cn("absolute inset-x-3 z-40 mt-1 rounded-2xl border border-white/10 bg-black/90 p-2", phone && more ? "top-[calc(100%+9.5rem)]" : "top-full")}>
              <TypeFilter types={types} onChange={setTypes} counts={countTypes(active)} />
            </div>
          ) : null}
        </section>
        <div className="relative min-h-0 flex-1">
          {canvas}
          {explain && !phone ? (
            <aside aria-label="Giải thích" className="surface absolute bottom-16 right-3 top-3 z-20 w-[min(24rem,calc(100%-1.5rem))] overflow-y-auto rounded-2xl p-4">
              <Button variant="ghost" className="float-right -mr-2 -mt-2 size-9 rounded-full p-0" aria-label="Ẩn giải thích" onClick={() => toggleExplain(false)}><X aria-hidden /></Button>
              {explanation}
            </aside>
          ) : null}
        </div>
      </div>

      {phone ? (
        <Drawer open={explain} onOpenChange={(v) => toggleExplain(v)} shouldScaleBackground={false}>
          <DrawerContent className="max-h-[85dvh]">
            <DrawerTitle className="sr-only">Giải thích đồ thị</DrawerTitle>
            <DrawerDescription className="sr-only">Chú giải, các mã nối với lựa chọn và bằng chứng</DrawerDescription>
            <div className="overflow-y-auto px-4 pb-6 pt-2">{explanation}</div>
          </DrawerContent>
        </Drawer>
      ) : null}
    </div>
  );
}

function countTypes(edges: KgEdge[]) {
  const c = new Map<RelType, number>();
  for (const e of edges) c.set(e.type, (c.get(e.type) ?? 0) + 1);
  return c;
}

function Dot({ color, dashed }: { color: string; dashed?: boolean }) {
  return dashed ? (
    <span aria-hidden className="inline-block w-5 shrink-0 border-t-2 border-dashed" style={{ borderColor: color }} />
  ) : (
    <span aria-hidden className="inline-block size-2.5 shrink-0 rounded-full" style={{ background: color }} />
  );
}

function TypeFilter({ types, onChange, counts }: { types: Set<RelType>; onChange: (s: Set<RelType>) => void; counts: Map<RelType, number> }) {
  return (
    <div className="flex flex-wrap gap-2" role="group" aria-label="Lọc theo loại quan hệ">
      {TYPE_ORDER.map((ty) => (
        <button
          key={ty}
          type="button"
          aria-pressed={types.has(ty)}
          onClick={() => {
            const s = new Set(types);
            if (s.has(ty)) s.delete(ty);
            else s.add(ty);
            onChange(s);
          }}
          className={cn("inline-flex h-11 items-center gap-2 rounded-full border px-3 text-sm transition-colors", types.has(ty) ? "border-foreground/40 bg-foreground/15" : "border-foreground/15 opacity-60 hover:bg-foreground/10")}
        >
          <Dot color={TYPES[ty].color} />
          {TYPES[ty].label}
          <span className="text-muted-foreground">{counts.get(ty) ?? 0}</span>
        </button>
      ))}
      <Button variant="ghost" className="h-11 rounded-full" onClick={() => onChange(new Set(types.size === TYPE_ORDER.length ? [] : TYPE_ORDER))}>
        {types.size === TYPE_ORDER.length ? "Bỏ chọn hết" : "Chọn hết"}
      </Button>
    </div>
  );
}

function Legend({ graph }: { graph: KgGraph }) {
  return (
    <details className="text-xs text-muted-foreground">
      <summary className="flex min-h-11 cursor-pointer items-center">Chú giải · đóng băng {viDate(graph.meta.frozen)} · cập nhật tới {viDate(graph.meta.updated)}</summary>
      <div className="space-y-2 pb-1">
        <p className="flex flex-wrap gap-x-4 gap-y-1">
          {Object.entries(graph.sectors).map(([k, name]) => (
            <span key={k} className="inline-flex items-center gap-1.5"><Dot color={SECTOR_COLOR[k] ?? EXTERNAL_COLOR} />{name}</span>
          ))}
          <span className="inline-flex items-center gap-1.5"><Dot color={EXTERNAL_COLOR} />Ngoài 48 mã</span>
        </p>
        <p className="flex flex-wrap gap-x-4 gap-y-1">
          <span className="inline-flex items-center gap-1.5"><span aria-hidden className="inline-block w-5 border-t-2 border-current" />Đã chấm (tin, BCTN)</span>
          <span className="inline-flex items-center gap-1.5"><Dot color="currentColor" dashed />Chưa kiểm (BCTC, cập nhật tuần)</span>
          <span>Màu cạnh = loại quan hệ (xem “Loại quan hệ”).</span>
        </p>
        <p>
          Một cạnh hiệu lực ở ngày xem khi bằng chứng mới nhất tới ngày đó chưa “kết thúc” và không cũ hơn {graph.meta.months} tháng. {graph.meta.credit}.
          {" "}Đồ thị đóng băng {viDate(graph.meta.frozen)} (sha256 {graph.meta.frozen_sha256.slice(0, 8)}…), {graph.meta.events.toLocaleString("vi-VN")} bằng chứng
          {graph.meta.events_live ? `, trong đó ${graph.meta.events_live} cập nhật tuần chưa kiểm` : ""}.
        </p>
      </div>
    </details>
  );
}

function Row({ onClick, children }: { onClick: () => void; children: ReactNode }) {
  return (
    <li>
      <button type="button" onClick={onClick} className="flex min-h-11 w-full flex-col gap-1 rounded-xl border border-foreground/10 bg-foreground/[0.04] px-3 py-2 text-left transition-colors hover:bg-foreground/[0.08]">
        {children}
      </button>
    </li>
  );
}

function TypeChips({ types }: { types: RelType[] }) {
  return (
    <span className="flex flex-wrap gap-x-3 gap-y-1 text-xs">
      {[...new Set(types)].map((ty) => <span key={ty} className="inline-flex items-center gap-1.5"><Dot color={TYPES[ty].color} />{TYPES[ty].label}</span>)}
    </span>
  );
}

function Unchecked({ conf }: { conf: KgEdge["conf"] }) {
  return conf === "nam" ? null : <span className="rounded-full bg-warning/15 px-2 py-0.5 text-[11px] text-warning">{CONF_LABEL[conf]}</span>;
}

function Overview({ graph, t, active, onNode }: { graph: KgGraph; t: string; active: KgEdge[]; onNode: (i: number) => void }) {
  const pairs = pairs48(graph.nodes, active);
  const partners = new Map<number, number>();
  for (const k of pairs) for (const i of splitKey(k)) partners.set(i, (partners.get(i) ?? 0) + 1);
  const top = [...partners.entries()].sort((a, b) => b[1] - a[1]).slice(0, 10);
  return (
    <div className="space-y-4">
      <div>
        <h2 className="text-base font-semibold">Ngày {viDate(t)}</h2>
        <p className="text-sm text-muted-foreground">{pairs.size} cặp mã có quan hệ · {partners.size}/48 mã có liên kết · {active.length.toLocaleString("vi-VN")} cạnh đang hiệu lực</p>
      </div>
      <p className="text-sm">Chạm một mã để xem các mã nối với nó (trực tiếp hoặc qua công ty ngoài sàn). Chạm một cạnh để xem bằng chứng.</p>
      <section aria-label="Mã nhiều liên kết nhất" className="space-y-2">
        <h3 className="text-sm font-semibold">Mã nhiều liên kết nhất</h3>
        <ul className="grid grid-cols-2 gap-2">
          {top.map(([i, n]) => (
            <Row key={i} onClick={() => onNode(i)}>
              <span className="font-mono font-semibold">{graph.nodes[i].id}</span>
              <span className="text-xs text-muted-foreground">{n} mã</span>
            </Row>
          ))}
        </ul>
      </section>
    </div>
  );
}

function NodePanel({ graph, i, t, active, links, onPair }: {
  graph: KgGraph;
  i: number;
  t: string;
  active: KgEdge[];
  links: ReturnType<typeof links48<KgEdge>>;
  onPair: (k: string) => void;
}) {
  const n = graph.nodes[i];
  const rows = new Map<number, { direct: KgEdge[]; via: Hop<KgEdge>[] }>();
  const ext = new Map<number, KgEdge[]>();
  for (const e of active) {
    if (e.s !== i && e.t !== i) continue;
    const j = e.s === i ? e.t : e.s;
    if (n.t48 && graph.nodes[j].t48) continue;
    ext.set(j, [...(ext.get(j) ?? []), e]);
  }
  if (n.t48) {
    for (const [k, es] of links.direct) {
      const [a, b] = splitKey(k);
      if (a === i || b === i) rows.set(a === i ? b : a, { direct: es, via: [] });
    }
    for (const [k, hs] of links.via) {
      const [a, b] = splitKey(k);
      if (a !== i && b !== i) continue;
      const j = a === i ? b : a;
      rows.set(j, { direct: rows.get(j)?.direct ?? [], via: hs });
    }
  }
  const sorted = [...rows.entries()].sort((p, q) => Number(!p[1].direct.length) - Number(!q[1].direct.length) || q[1].direct.length - p[1].direct.length || graph.nodes[p[0]].id.localeCompare(graph.nodes[q[0]].id));
  const extRows = [...ext.entries()].sort((p, q) => q[1].length - p[1].length).slice(0, 60);
  return (
    <div className="space-y-4">
      <div>
        <span className="mb-1 inline-block rounded-md bg-foreground/10 px-2 py-0.5 text-[10px] font-semibold tracking-wider text-muted-foreground">
          {n.t48 ? `NIÊM YẾT · ${(graph.sectors[n.sector ?? ""] ?? "").toUpperCase()}` : "THỰC THỂ NGOÀI SÀN"}
        </span>
        <h2 className="text-lg font-semibold">{n.t48 ? <span className="font-mono">{n.id}</span> : n.label}</h2>
        <p className="text-sm text-muted-foreground">
          {n.t48 ? graph.sectors[n.sector ?? ""] ?? "" : "Ngoài 48 mã"} · ngày {viDate(t)}
          {n.t48 ? ` · nối ${rows.size} mã` : ""}
        </p>
      </div>
      {n.t48 ? (
        <section aria-label="Mã có quan hệ" className="space-y-2">
          <h3 className="text-sm font-semibold">Mã có quan hệ ({rows.size})</h3>
          {rows.size === 0 ? <p className="text-sm text-muted-foreground">Không có mã nào nối tới ở ngày này.</p> : null}
          <ul className="space-y-2">
            {sorted.map(([j, r]) => {
              const since = r.direct.length
                ? r.direct.map((e) => sinceAt(e, t) ?? "").sort()[0]
                : r.via.map((h) => [sinceAt(h.a, t) ?? "", sinceAt(h.b, t) ?? ""].sort()[1]).sort()[0];
              const srcs = r.direct.length ? r.direct.flatMap((e) => e.src) : r.via.flatMap((h) => [...h.a.src, ...h.b.src]);
              const unchecked = (r.direct.length ? r.direct : r.via.flatMap((h) => [h.a, h.b])).every((e) => e.conf !== "nam");
              return (
                <Row key={j} onClick={() => onPair(pairKey(i, j))}>
                  <span className="flex items-center justify-between gap-2">
                    <span className="font-mono font-semibold">{graph.nodes[j].id}</span>
                    {unchecked ? <Unchecked conf="bctc" /> : null}
                  </span>
                  {r.direct.length ? <TypeChips types={r.direct.map((e) => e.type)} /> : null}
                  <span className="text-xs text-muted-foreground">
                    {r.direct.length ? "Trực tiếp" : "Gián tiếp"}
                    {r.via.length ? ` · qua ${graph.nodes[r.via[0].x].label}${r.via.length > 1 ? ` và ${r.via.length - 1} đường khác` : ""}` : ""}
                    {` · ${srcText(srcs)}`}
                    {since ? ` · từ ${viDate(since)}` : ""}
                  </span>
                </Row>
              );
            })}
          </ul>
        </section>
      ) : null}
      <section aria-label={n.t48 ? "Công ty ngoài sàn" : "Liên kết"} className="space-y-2">
        <h3 className="text-sm font-semibold">{n.t48 ? `Công ty ngoài sàn (${ext.size})` : `Liên kết (${ext.size})`}</h3>
        <ul className="space-y-2">
          {extRows.map(([j, es]) => (
            <Row key={j} onClick={() => onPair(pairKey(i, j))}>
              <span className="flex items-center justify-between gap-2">
                <span className={cn("min-w-0 truncate", graph.nodes[j].t48 && "font-mono font-semibold")}>{graph.nodes[j].label}</span>
                {es.every((e) => e.conf !== "nam") ? <Unchecked conf={es[0].conf} /> : null}
              </span>
              <TypeChips types={es.map((e) => e.type)} />
            </Row>
          ))}
        </ul>
        {ext.size > extRows.length ? <p className="text-xs text-muted-foreground">Hiện {extRows.length}/{ext.size}. Bật “Thực thể ngoài 48 mã” và phóng to để xem hết.</p> : null}
      </section>
    </div>
  );
}

function PairPanel({ graph, a, b, t, via, onBack, onPair, onNode }: {
  graph: KgGraph;
  a: number;
  b: number;
  t: string;
  via: Hop<KgEdge>[];
  onBack: () => void;
  onPair: (k: string) => void;
  onNode: (i: number) => void;
}) {
  const [x, y] = a < b ? [a, b] : [b, a];
  const known = graph.edges
    .filter((e) => e.s === x && e.t === y && e.on.length && e.on[0][0] <= t)
    .sort((p, q) => Number(isOn(q, t)) - Number(isOn(p, t)) || TYPE_ORDER.indexOf(p.type) - TYPE_ORDER.indexOf(q.type));
  const name = (i: number) => (graph.nodes[i].t48 ? graph.nodes[i].id : graph.nodes[i].label);
  return (
    <div className="space-y-4">
      <Button variant="ghost" className="-ml-2 h-11 gap-1 rounded-xl" onClick={onBack}><ArrowLeft aria-hidden /> Quay lại</Button>
      <div>
        <h2 className="text-lg font-semibold">
          <button type="button" className="hover:underline" onClick={() => onNode(x)}>{name(x)}</button>
          {" — "}
          <button type="button" className="hover:underline" onClick={() => onNode(y)}>{name(y)}</button>
        </h2>
        <p className="text-sm text-muted-foreground">Bằng chứng tới ngày {viDate(t)}; bằng chứng sau ngày này bị ẩn.</p>
      </div>
      {known.length === 0 && via.length === 0 ? <p className="text-sm text-muted-foreground">Chưa có quan hệ trực tiếp ở ngày này.</p> : null}
      {known.map((e, k) => <EdgeSection key={e.id} edge={e} t={t} open={k === 0} />)}
      {via.length ? (
        <section aria-label="Đường qua công ty ngoài sàn" className="space-y-2">
          <h3 className="text-sm font-semibold">Qua công ty ngoài sàn ({via.length})</h3>
          <ul className="space-y-2">
            {via.slice(0, 40).map((h, k) => {
              const start = [sinceAt(h.a, t) ?? "", sinceAt(h.b, t) ?? ""].sort()[1];
              return (
                <Row key={k} onClick={() => onPair(pairKey(h.a.s === h.x ? h.a.t : h.a.s, h.x))}>
                  <span className="min-w-0 truncate text-sm">{graph.nodes[h.x].label}</span>
                  <span className="text-xs text-muted-foreground">
                    {name(h.a.s === h.x ? h.a.t : h.a.s)}: {TYPES[h.a.type].label} · {name(h.b.s === h.x ? h.b.t : h.b.s)}: {TYPES[h.b.type].label}
                    {start ? ` · từ ${viDate(start)}` : ""} · {srcText([...h.a.src, ...h.b.src])}
                  </span>
                </Row>
              );
            })}
          </ul>
        </section>
      ) : null}
    </div>
  );
}

function EdgeSection({ edge, t, open: initial }: { edge: KgEdge; t: string; open: boolean }) {
  const [open, setOpen] = useState(initial);
  const on = isOn(edge, t);
  return (
    <section className="rounded-xl border border-foreground/10">
      <button type="button" aria-expanded={open} onClick={() => setOpen(!open)} className="flex min-h-11 w-full items-center gap-2 px-3 py-2 text-left">
        <Dot color={TYPES[edge.type].color} />
        <span className="flex-1">
          <span className="font-medium">{TYPES[edge.type].label}</span>
          <span className="block text-xs text-muted-foreground">
            {on ? `Hiệu lực từ ${viDate(sinceAt(edge, t)!)}` : "Không hiệu lực ở ngày này"} · {srcText(edge.src)}
          </span>
        </span>
        <Unchecked conf={edge.conf} />
        <ChevronDown aria-hidden className={cn("size-4 shrink-0 transition-transform", open && "rotate-180")} />
      </button>
      {open ? <EvidenceList id={edge.id} t={t} /> : null}
    </section>
  );
}

function EvidenceList({ id, t }: { id: string; t: string }) {
  const q = useQuery({ queryKey: ["data", "kg", "evidence", id], queryFn: () => dataApi.kgEvidence(id), staleTime: Infinity, retry: false });
  if (q.error) return <p role="alert" className="px-3 pb-3 text-sm text-destructive">{errorText(q.error)}</p>;
  if (!q.data) return <p className="px-3 pb-3 text-sm text-muted-foreground" role="status">Đang tải bằng chứng…</p>;
  const seen = q.data.filter((e) => e.d <= t);
  const later = q.data.length - seen.length;
  return (
    <div className="space-y-2 px-3 pb-3">
      <ul className="space-y-2">
        {seen.map((e, k) => <EvidenceItem key={k} e={e} t={t} />)}
      </ul>
      {later ? <p className="text-xs text-muted-foreground">{later} bằng chứng sau {viDate(t)} đang ẩn (chưa biết ở ngày này).</p> : null}
    </div>
  );
}

function EvidenceItem({ e, t }: { e: Evidence; t: string }) {
  const r = e.ref;
  const runDone = e.to !== undefined && e.to <= t;
  return (
    <li className="rounded-lg bg-foreground/[0.04] p-2 text-sm">
      <p className="flex flex-wrap items-center gap-x-2 text-xs text-muted-foreground">
        <span className="font-mono tabular-nums">{viDate(e.d)}{runDone && e.to !== e.d ? ` → ${viDate(e.to!)}` : ""}</span>
        <span>{SOURCE_LABEL[e.src] ?? e.src}</span>
        {e.st === "ended" ? <span className="text-destructive">kết thúc</span> : null}
        {e.live ? <Unchecked conf="live" /> : e.src.startsWith("bctc") ? <Unchecked conf="bctc" /> : null}
      </p>
      <p>{e.mech}</p>
      <p className="text-xs text-muted-foreground">
        {r.kind === "news" ? (
          safeUrl(r.url) ? (
            <a href={safeUrl(r.url)!} target="_blank" rel="noopener noreferrer" className="inline-flex items-start gap-1 underline-offset-2 hover:underline">
              <ExternalLink aria-hidden className="mt-0.5 size-3 shrink-0" />
              <span>{r.title ?? r.url}{r.site ? ` (${r.site})` : ""}</span>
            </a>
          ) : (
            `${r.title ?? `Bài ${r.article}`}`
          )
        ) : r.kind === "bctn" ? (
          `Báo cáo thường niên ${r.report}${r.page ? ` · trang ${r.page}` : ""}`
        ) : (
          `BCTC ${r.period}${runDone && r.period_to ? ` → ${r.period_to} (${e.n} kỳ)` : ""} · ${runDone && r.file_to ? r.file_to : r.file}${(runDone ? r.page_to ?? r.page : r.page) ? ` tr. ${runDone ? r.page_to ?? r.page : r.page}` : ""}`
        )}
      </p>
    </li>
  );
}
