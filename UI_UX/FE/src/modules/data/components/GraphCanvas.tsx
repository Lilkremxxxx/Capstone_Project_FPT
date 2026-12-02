import { Maximize2, Minus, Plus } from "lucide-react";
import { useEffect, useRef } from "react";

import { Button } from "@/components/ui/button";

// Canvas 2D renderer with precomputed positions: no force simulation and no render loop. A frame is drawn only when
// something changes (scene, camera, size), so a hidden tab or an idle page costs nothing.

export type DrawNode = { x: number; y: number; r: number; color: string; label: string; ticker: boolean; dim: boolean; label_on: boolean };
export type DrawEdge = { a: number; b: number; color: string; dashed: boolean; dim: boolean; bend: number; pair: string; bold: boolean };
export type Scene = { nodes: Map<number, DrawNode>; edges: DrawEdge[]; fit: number[]; fitKey: string; selected: number | null };

type Props = {
  scene: Scene;
  reducedMotion: boolean;
  label: string;
  onNode: (i: number) => void;
  onPair: (pair: string) => void;
  onEmpty: () => void;
};

type Cam = { x: number; y: number; k: number };

const TAP_MOVE = 8;

export function GraphCanvas({ scene, reducedMotion, label, onNode, onPair, onEmpty }: Props) {
  const wrap = useRef<HTMLDivElement>(null);
  const canvas = useRef<HTMLCanvasElement>(null);
  const cam = useRef<Cam>({ x: 0, y: 0, k: 40 });
  const size = useRef({ w: 1, h: 1, dpr: 1 });
  const frame = useRef(0);
  const anim = useRef(0);
  const touched = useRef(false); // the user moved the camera: a resize must not undo that
  const live = useRef({ scene, onNode, onPair, onEmpty });
  live.current = { scene, onNode, onPair, onEmpty };

  const screen = (n: { x: number; y: number }) => {
    const c = cam.current, s = size.current;
    return [(n.x - c.x) * c.k + s.w / 2, (c.y - n.y) * c.k + s.h / 2] as const; // world y points up
  };

  const draw = () => {
    frame.current = 0;
    const el = canvas.current;
    const ctx = el?.getContext("2d");
    if (!el || !ctx) return;
    const started = performance.now();
    const { w, h, dpr } = size.current;
    const { nodes, edges, selected } = live.current.scene;
    const ink = getComputedStyle(el).color;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);
    ctx.lineCap = "round";

    // edges, batched by style so a frame is a few dozen strokes
    const batches = new Map<string, DrawEdge[]>();
    for (const e of edges) {
      const k = `${e.color}|${e.dashed}|${e.dim}|${e.bold}`;
      const list = batches.get(k);
      if (list) list.push(e);
      else batches.set(k, [e]);
    }
    for (const [k, list] of batches) {
      const [color, dashed, dim, bold] = k.split("|");
      ctx.strokeStyle = color;
      ctx.globalAlpha = dim === "true" ? 0.06 : bold === "true" ? 0.95 : 0.55;
      ctx.lineWidth = bold === "true" ? 2.2 : 1;
      ctx.setLineDash(dashed === "true" ? [4, 3] : []);
      ctx.beginPath();
      for (const e of list) {
        const a = nodes.get(e.a), b = nodes.get(e.b);
        if (!a || !b) continue;
        const [x1, y1] = screen(a), [x2, y2] = screen(b);
        ctx.moveTo(x1, y1);
        if (e.bend) {
          const [cx, cy] = control(x1, y1, x2, y2, e.bend);
          ctx.quadraticCurveTo(cx, cy, x2, y2);
        } else ctx.lineTo(x2, y2);
      }
      ctx.stroke();
    }
    ctx.setLineDash([]);

    // nodes: unlisted first, tickers on top
    for (const pass of [false, true]) {
      for (const [i, n] of nodes) {
        if (n.ticker !== pass) continue;
        const [x, y] = screen(n);
        if (x < -40 || y < -40 || x > w + 40 || y > h + 40) continue;
        ctx.globalAlpha = n.dim ? 0.18 : 1;
        ctx.beginPath();
        ctx.arc(x, y, n.r, 0, Math.PI * 2);
        ctx.fillStyle = n.color;
        ctx.fill();
        if (n.ticker) {
          ctx.lineWidth = 1;
          ctx.strokeStyle = "rgba(255,255,255,.7)";
          ctx.stroke();
        }
        if (i === selected) {
          ctx.globalAlpha = 1;
          ctx.lineWidth = 2.5;
          ctx.strokeStyle = ink;
          ctx.beginPath();
          ctx.arc(x, y, n.r + 4, 0, Math.PI * 2);
          ctx.stroke();
        }
      }
    }
    // labels last so lines never cross them; a label that would overlap one already drawn is skipped (dense core on
    // phones), so the selected node, then lit nodes, then tickers and big nodes win. Stable sort keeps the old order on ties.
    ctx.textAlign = "center";
    ctx.textBaseline = "top";
    const order = [...nodes]
      .filter(([, n]) => n.ticker || n.label_on)
      .sort(([i, a], [j, b]) => Number(j === selected) - Number(i === selected) || Number(a.dim) - Number(b.dim) || Number(b.ticker) - Number(a.ticker) || b.r - a.r);
    const placed: number[][] = [];
    let shown = 0;
    for (const [i, n] of order) {
      if (!n.ticker && shown > 250) continue; // a crowded full view keeps only the nearest-to-focus labels
      const [x, y] = screen(n);
      if (x < 0 || y < 0 || x > w || y > h) continue;
      ctx.font = n.ticker ? "600 12px Inter Variable, Inter, sans-serif" : "11px Inter Variable, Inter, sans-serif";
      const text = n.ticker ? n.label : n.label.slice(0, 32);
      const half = ctx.measureText(text).width / 2 + 2, top = y + n.r + 3;
      const box = [x - half, top, x + half, top + 14];
      if (i !== selected && placed.some((p) => box[0] < p[2] && box[2] > p[0] && box[1] < p[3] && box[3] > p[1])) continue;
      placed.push(box);
      if (!n.ticker) shown++;
      ctx.globalAlpha = n.dim ? 0.3 : 1;
      ctx.fillStyle = ink;
      ctx.fillText(text, x, y + n.r + 3);
    }
    ctx.globalAlpha = 1;
    el.dataset.drawMs = (performance.now() - started).toFixed(1); // cheap probe for the perf check (shoot.mjs)
  };

  const redraw = () => {
    if (!frame.current) frame.current = requestAnimationFrame(draw);
  };

  const fitTo = (ids: number[], animate: boolean) => {
    const { nodes } = live.current.scene;
    const pts = ids.map((i) => nodes.get(i)).filter((n): n is DrawNode => Boolean(n));
    if (!pts.length) return;
    const xs = pts.map((p) => p.x), ys = pts.map((p) => p.y);
    const [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
    const { w, h } = size.current, pad = Math.min(48, w * 0.05); // thin margin on phones: the layout is wider than tall
    const k = Math.min(160, Math.max(4, (w - pad * 2) / Math.max(x1 - x0, 0.5)), (h - pad * 2) / Math.max(y1 - y0, 0.5));
    const to = { x: (x0 + x1) / 2, y: (y0 + y1) / 2, k };
    touched.current = false;
    cancelAnimationFrame(anim.current);
    if (!animate) {
      cam.current = to;
      redraw();
      return;
    }
    const from = { ...cam.current }, t0 = performance.now();
    const step = (now: number) => {
      const p = Math.min(1, (now - t0) / 350), e = 1 - (1 - p) ** 3;
      cam.current = { x: from.x + (to.x - from.x) * e, y: from.y + (to.y - from.y) * e, k: from.k * (to.k / from.k) ** e };
      draw();
      if (p < 1) anim.current = requestAnimationFrame(step);
    };
    anim.current = requestAnimationFrame(step);
  };

  const zoomAt = (factor: number, sx: number, sy: number) => {
    touched.current = true;
    const c = cam.current, s = size.current;
    const k = Math.min(400, Math.max(4, c.k * factor));
    const wx = c.x + (sx - s.w / 2) / c.k, wy = c.y - (sy - s.h / 2) / c.k;
    cam.current = { k, x: wx - (sx - s.w / 2) / k, y: wy + (sy - s.h / 2) / k };
    redraw();
  };

  // size + device pixel ratio (capped: 1.5 on touch screens, 2 elsewhere)
  useEffect(() => {
    const el = wrap.current, cv = canvas.current;
    if (!el || !cv) return;
    const coarse = window.matchMedia("(pointer: coarse)").matches;
    const ro = new ResizeObserver(() => {
      const { width, height } = el.getBoundingClientRect();
      const dpr = Math.min(window.devicePixelRatio || 1, coarse ? 1.5 : 2);
      size.current = { w: Math.max(1, width), h: Math.max(1, height), dpr };
      cv.width = Math.round(width * dpr);
      cv.height = Math.round(height * dpr);
      if (!touched.current) fitTo(live.current.scene.fit, false); // layout still settling (fonts, sheet): keep it framed
      else redraw();
    });
    ro.observe(el);
    return () => ro.disconnect();
    // mount only; everything else is read from refs
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(redraw); // any new scene
  // eslint-disable-next-line react-hooks/exhaustive-deps
  useEffect(() => fitTo(scene.fit, !reducedMotion), [scene.fitKey]);
  useEffect(() => () => {
    cancelAnimationFrame(frame.current);
    cancelAnimationFrame(anim.current);
  }, []);

  // pan (1 pointer), pinch (2 pointers), wheel zoom, tap = select
  useEffect(() => {
    const cv = canvas.current;
    if (!cv) return;
    const pts = new Map<number, { x: number; y: number }>();
    let start = { x: 0, y: 0, t: 0 }, moved = false;
    const pos = (e: PointerEvent | WheelEvent) => {
      const r = cv.getBoundingClientRect();
      return { x: e.clientX - r.left, y: e.clientY - r.top };
    };
    const down = (e: PointerEvent) => {
      cv.setPointerCapture(e.pointerId);
      pts.set(e.pointerId, pos(e));
      if (pts.size === 1) {
        start = { ...pos(e), t: performance.now() };
        moved = false;
      }
      cancelAnimationFrame(anim.current);
    };
    const move = (e: PointerEvent) => {
      const prev = pts.get(e.pointerId);
      if (!prev) return;
      const p = pos(e);
      if (pts.size === 1) {
        if (Math.hypot(p.x - start.x, p.y - start.y) > TAP_MOVE) moved = touched.current = true;
        const c = cam.current;
        cam.current = { ...c, x: c.x - (p.x - prev.x) / c.k, y: c.y + (p.y - prev.y) / c.k };
        pts.set(e.pointerId, p);
        redraw();
      } else if (pts.size === 2) {
        moved = true;
        const [o] = [...pts.entries()].filter(([id]) => id !== e.pointerId).map(([, v]) => v);
        const d0 = Math.hypot(prev.x - o.x, prev.y - o.y), d1 = Math.hypot(p.x - o.x, p.y - o.y);
        pts.set(e.pointerId, p);
        if (d0 > 0) zoomAt(d1 / d0, (p.x + o.x) / 2, (p.y + o.y) / 2);
      }
    };
    const up = (e: PointerEvent) => {
      if (!pts.delete(e.pointerId)) return;
      if (pts.size || moved || performance.now() - start.t > 600) return;
      tap(start.x, start.y, e.pointerType === "touch" ? 22 : 10);
    };
    const wheel = (e: WheelEvent) => {
      e.preventDefault();
      const p = pos(e);
      zoomAt(Math.exp(-e.deltaY * 0.0015), p.x, p.y);
    };
    const tap = (x: number, y: number, slop: number) => {
      const { nodes, edges } = live.current.scene;
      let best: number | null = null, bd = Infinity;
      for (const [i, n] of nodes) {
        if (n.dim) continue;
        const [sx, sy] = screen(n);
        const d = Math.hypot(sx - x, sy - y) - n.r;
        if (d < slop && d < bd) [best, bd] = [i, d];
      }
      if (best !== null) return live.current.onNode(best);
      let pair: string | null = null, pd = slop * 0.6;
      for (const e of edges) {
        const a = nodes.get(e.a), b = nodes.get(e.b);
        if (!a || !b || e.dim) continue;
        const [x1, y1] = screen(a), [x2, y2] = screen(b);
        const [cx, cy] = e.bend ? control(x1, y1, x2, y2, e.bend) : [(x1 + x2) / 2, (y1 + y2) / 2];
        const mx = e.bend ? (x1 + 2 * cx + x2) / 4 : cx, my = e.bend ? (y1 + 2 * cy + y2) / 4 : cy; // curve midpoint
        const d = Math.min(segDist(x, y, x1, y1, mx, my), segDist(x, y, mx, my, x2, y2));
        if (d < pd) [pair, pd] = [e.pair, d];
      }
      if (pair) live.current.onPair(pair);
      else live.current.onEmpty();
    };
    cv.addEventListener("pointerdown", down);
    cv.addEventListener("pointermove", move);
    cv.addEventListener("pointerup", up);
    cv.addEventListener("pointercancel", up);
    cv.addEventListener("wheel", wheel, { passive: false });
    return () => {
      cv.removeEventListener("pointerdown", down);
      cv.removeEventListener("pointermove", move);
      cv.removeEventListener("pointerup", up);
      cv.removeEventListener("pointercancel", up);
      cv.removeEventListener("wheel", wheel);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const center = () => [size.current.w / 2, size.current.h / 2] as const;
  return (
    <div ref={wrap} className="relative h-full w-full overflow-hidden">
      <canvas ref={canvas} role="img" aria-label={label} className="block h-full w-full touch-none select-none text-foreground" style={{ width: "100%", height: "100%" }} />
      <div className="absolute bottom-3 left-3 flex flex-col gap-2">
        <Button size="icon" variant="outline" className="size-11 rounded-xl bg-background/70 backdrop-blur" aria-label="Phóng to" onClick={() => zoomAt(1.4, ...center())}><Plus /></Button>
        <Button size="icon" variant="outline" className="size-11 rounded-xl bg-background/70 backdrop-blur" aria-label="Thu nhỏ" onClick={() => zoomAt(1 / 1.4, ...center())}><Minus /></Button>
        <Button size="icon" variant="outline" className="size-11 rounded-xl bg-background/70 backdrop-blur" aria-label="Vừa khung" onClick={() => fitTo(live.current.scene.fit, !reducedMotion)}><Maximize2 /></Button>
      </div>
    </div>
  );
}

function control(x1: number, y1: number, x2: number, y2: number, bend: number) {
  const dx = x2 - x1, dy = y2 - y1, len = Math.hypot(dx, dy) || 1;
  const off = bend * Math.min(14, len / 5);
  return [(x1 + x2) / 2 - (dy / len) * off, (y1 + y2) / 2 + (dx / len) * off] as const;
}

function segDist(px: number, py: number, x1: number, y1: number, x2: number, y2: number) {
  const dx = x2 - x1, dy = y2 - y1, l2 = dx * dx + dy * dy;
  const u = l2 ? Math.max(0, Math.min(1, ((px - x1) * dx + (py - y1) * dy) / l2)) : 0;
  return Math.hypot(px - (x1 + u * dx), py - (y1 + u * dy));
}
