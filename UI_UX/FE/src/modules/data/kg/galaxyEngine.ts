// Imperative 3D scene of the "universe" view: a port of Nam's FinSTAR_KG_viz/kg_galaxy.html (stars with 4-point sparks,
// evidence dust + constellation lines, black hole, swirl, smoke, far stars, comets, bloom, sector-cluster layout,
// intro glide, auto-rotate, fly-to, particles on new links). Data: kg_graph.json via galaxy.ts, not Nam's data.js.
// The force layout runs once per data set (warm-up, then frozen): time, type filter and focus only restyle.
import ForceGraph3D from "3d-force-graph";
import { animate } from "framer-motion";
import * as THREE from "three";
import { UnrealBloomPass } from "three/examples/jsm/postprocessing/UnrealBloomPass.js";

import { holdBackground } from "@/design/background/hold";
import { makeBlackHole } from "@/modules/data/kg/blackhole";
import { activeAt, type Dust, dustOf, dustUntil, galaxySet, selectedEdges } from "@/modules/data/kg/galaxy";
import { type KgGraph, type RelType, TYPES, viDate } from "@/modules/data/kg/model";

export type GalaxyInput = {
  graph: KgGraph;
  t: string;
  types: Set<RelType>;
  ext: boolean;
  focus: number | null;
  pair: [number, number] | null;
  reducedMotion: boolean;
  onNode: (i: number) => void;
  onPair: (key: string) => void;
  onEmpty: () => void;
  onFail: () => void;
};
export type Snap = { edges: number[]; nodesSet: number[]; dust: Dust[]; anchor: number[]; shown: number; links: number[]; nodes: Set<number>; deg: Map<number, number> };
export type UiHooks = {
  hub: HTMLElement; // "VN48" button, placed above the hole every frame
  fps: HTMLElement;
  onChange: () => void; // new snapshot (time, filter, focus, data)
  onSector: (g: string | null) => void;
  onSpin: (on: boolean) => void;
};
export type Engine = {
  setData: (ext: boolean) => void;
  restyle: () => void;
  zoom: (k: number) => void;
  home: () => void;
  spin: (on?: boolean) => boolean;
  focusSector: (g: string | null) => void;
  setGlow: (v: number) => void;
  setEdges: (v: number) => void;
  intro: () => void; // full view entry: glide in from far away while the glow fades up
  snap: () => Snap;
  dispose: () => void;
};

/** Default bloom strength (Nam used 0.7, a later pass 0.4; 0.6 keeps the stars bright without the old glare).
 *  Slider default, reset and phones use it too. */
export const GLOW = 0.6;
/** How long a relation that just appeared stays highlighted (time slider / play / tour), ms. */
const FLASH = 1800;
/** Motion clock wraps here so float precision stays fine on mediump phone GPUs in long sessions. The swirl cycle (240 s)
 *  divides it, so the inflow has no jump at the wrap. */
const WRAP = 3600;

type GNode = { id: number; i: number; t48: boolean; sector: string | null; x?: number; y?: number; z?: number; vx?: number; vy?: number; vz?: number; core?: THREE.Sprite; spark?: THREE.Sprite; obj?: THREE.Group; vis?: number; r?: number; ph?: number };
/** Black hole size (world units of rs). HOME view: shadow + golden ring about 1/8 of the frame width, as in the reference
 *  clip; the disk stops at 6 rs so the hole reads "medium" and nothing of it fills the frame up close. */
const RS = 22;
/** Link fade-in / fade-out (ms) when a selection draws or hides its relations; the stagger runs outward on top. */
const LINK_IN = 450, LINK_OUT = 250, STAGGER = 400;
type GLink = { e: number; source: GNode | number; target: GNode | number };

/** "Công ty TNHH Một Thành viên Vinpearl" -> "Vinpearl": labels near a focus stay short. */
export const shortName = (s: string) => s.replace(/^(tổng )?công ty\s+(tnhh|cổ phần|cp)?\s*(một thành viên|mtv)?\s*/i, "").slice(0, 30);
export const pairKey = (a: number, b: number) => (a < b ? `${a}-${b}` : `${b}-${a}`);
const idOf = (x: GNode | number) => (typeof x === "object" ? x.id : x);

function canvasTex(w: number, h: number, draw: (x: CanvasRenderingContext2D, w: number, h: number) => void) {
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  draw(c.getContext("2d")!, w, h);
  return new THREE.CanvasTexture(c);
}

export function createGalaxy(wrap: HTMLDivElement, host: HTMLDivElement, labelBox: HTMLDivElement, tip: HTMLDivElement, live: { current: GalaxyInput }, ui: UiHooks): Engine {
  const coarse = window.matchMedia("(pointer: coarse)").matches;
  // phones: fewer particles, half-size glow, cheaper black hole. Decided by the device, not the frame: a laptop's
  // in-page frame can be < 700 px wide, and the scene is built once, so full view could never get the full scene back.
  const lite = coarse || Math.min(window.screen.width, window.screen.height) < 500;
  const compact = wrap.clientWidth < 520; // phone-width frame: sector labels show the name only
  const P = () => live.current;
  const graph = P().graph;
  const N = graph.nodes, E = graph.edges;
  const disposables: { dispose: () => void }[] = [];
  const keep = <T extends { dispose: () => void }>(x: T) => (disposables.push(x), x);

  // ---------- textures (Nam's) ----------
  const starTex = keep(canvasTex(64, 64, (x) => {
    const g = x.createRadialGradient(32, 32, 0, 32, 32, 32);
    g.addColorStop(0, "#fff"); g.addColorStop(0.15, "rgba(255,255,255,.85)"); g.addColorStop(0.4, "rgba(255,255,255,.12)"); g.addColorStop(1, "rgba(255,255,255,0)");
    x.fillStyle = g; x.fillRect(0, 0, 64, 64);
  }));
  const sparkTex = keep(canvasTex(128, 128, (x) => {
    x.translate(64, 64);
    for (const [w, h] of [[64, 1.6], [1.6, 64]]) {
      const g = w > h ? x.createLinearGradient(-64, 0, 64, 0) : x.createLinearGradient(0, -64, 0, 64);
      g.addColorStop(0, "rgba(255,255,255,0)"); g.addColorStop(0.5, "rgba(255,255,255,1)"); g.addColorStop(1, "rgba(255,255,255,0)");
      x.fillStyle = g; x.fillRect(-w, -h, 2 * w, 2 * h);
    }
    const r = x.createRadialGradient(0, 0, 0, 0, 0, 14); r.addColorStop(0, "rgba(255,255,255,1)"); r.addColorStop(1, "rgba(255,255,255,0)");
    x.fillStyle = r; x.fillRect(-14, -14, 28, 28);
  }));
  const smokeTex = keep(canvasTex(256, 256, (x) => {
    for (let i = 0; i < 90; i++) {
      const cx = 128 + (Math.random() - 0.5) * 170, cy = 128 + (Math.random() - 0.5) * 120, r = 14 + Math.random() * 55;
      const g = x.createRadialGradient(cx, cy, 0, cx, cy, r);
      g.addColorStop(0, "rgba(255,255,255,.07)"); g.addColorStop(1, "rgba(255,255,255,0)");
      x.fillStyle = g; x.fillRect(0, 0, 256, 256);
    }
  }));
  const sprite = (map: THREE.Texture, color: number, opacity: number, sx: number, sy = sx, additive = true) => {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map, color, opacity, transparent: true, depthWrite: false, blending: additive ? THREE.AdditiveBlending : THREE.NormalBlending }));
    s.scale.set(sx, sy, 1);
    return s;
  };

  // ---------- engine ----------
  // shortcut: 3d-force-graph's generic instance typings are loose; the accessors below are checked by hand.
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const G: any = new ForceGraph3D(host, { controlType: "orbit", rendererConfig: { antialias: !lite, powerPreference: "high-performance" } });
  const renderer: THREE.WebGLRenderer = G.renderer();
  const pr = coarse ? 1 : Math.min(1.5, window.devicePixelRatio || 1); // the viewer pays for every pixel
  renderer.setPixelRatio(pr);
  G.postProcessingComposer().setPixelRatio(pr);
  const lost = (e: Event) => {
    e.preventDefault();
    P().onFail();
  };
  renderer.domElement.addEventListener("webglcontextlost", lost);

  const evCount = new Map<number, number>();
  let set = { nodes: [] as number[], edges: [] as number[] };
  let gnodes: GNode[] = [], glinks: GLink[] = [], dust: Dust[] = [], anchor: number[] = [];
  let gIndex = new Map<number, number>(), linkObj = new Map<number, GLink>();
  let act = { links: [] as number[], nodes: new Set<number>(), deg: new Map<number, number>() };
  let linkOn = new Set<number>(), near: Set<number> | null = null, sector: string | null = null;
  let edgeA = 0.07; // edge opacity (Nam's "Edges" slider)
  let glowNow = GLOW;
  const flashUntil = new Map<number, number>(), nodeFlash = new Map<number, number>(); // link / node -> end time (ms)
  const timers = new Set<number>();
  const later = (fn: () => void, ms: number) => {
    const id = window.setTimeout(() => {
      timers.delete(id);
      fn();
    }, ms);
    timers.add(id);
  };
  const sectors = Object.keys(graph.sectors);
  const centers = Object.fromEntries(sectors.map((g, i) => {
    const y = 1 - (2 * (i + 0.5)) / sectors.length, r = Math.sqrt(1 - y * y), th = i * 2.39996;
    return [g, { x: 270 * r * Math.cos(th), y: 200 * y, z: 270 * r * Math.sin(th) }];
  }));
  const byId = (i: number) => gnodes[gIndex.get(i)!];

  const makeNode = (n: GNode) => {
    const g = new THREE.Group(), e = evCount.get(n.i) ?? 1;
    const r = n.t48 ? 1.1 + Math.sqrt(e) * 0.12 : 0.6 + Math.sqrt(e) * 0.06;
    n.core = sprite(starTex, n.t48 ? 0xfff4e6 : 0xc9d1de, n.t48 ? 1 : 0.75, r * 2.4);
    g.add(n.core);
    if (n.t48) {
      n.spark = sprite(sparkTex, 0xfff1de, 0.85, r * 7);
      g.add(n.spark);
    }
    n.r = r;
    n.ph = Math.random() * 6.3;
    n.vis = n.t48 ? 1 : 0; // the default sky is the 48 tickers only
    g.visible = n.t48;
    n.obj = g;
    return g;
  };
  const inFocus = (i: number) => !near || near.has(i);
  const WHITE = new THREE.Color(1, 1, 1);
  const tint = (hex: string, k: number) => new THREE.Color(hex).lerp(WHITE, 1 - k);
  // one material per relation, hidden until a selection draws it
  const linkMats = new Map<number, THREE.LineBasicMaterial>();
  const linkMat = (e: number) => {
    let m = linkMats.get(e);
    if (!m) {
      m = new THREE.LineBasicMaterial({ color: tint(TYPES[E[e].type].color, 0.35), transparent: true, opacity: 0, depthWrite: false, visible: false });
      linkMats.set(e, m);
    }
    return m;
  };
  const baseAlpha = () => Math.min(0.95, 0.35 + edgeA * 5);
  const fading = new Map<number, { t0: number; dir: 1 | -1 }>(); // relation -> fade start (ms) and direction
  let selSet = new Set<number>(), visNodes = new Set<number>();
  const nameOf = (i: number) => (N[i].t48 ? N[i].id : N[i].label);
  /** Where a reveal starts: the focused star, else the middle of the selected pair / sector stars. */
  function focusPoint(): { x: number; y: number; z: number } | null {
    const { focus, pair } = P();
    const ids = focus !== null ? [focus] : pair ? [...pair] : sector ? set.nodes.filter((i) => N[i].t48 && N[i].sector === sector) : [];
    const ns = ids.map((i) => byId(i)).filter((n): n is GNode => n?.x !== undefined);
    if (!ns.length) return null;
    return { x: ns.reduce((a, n) => a + n.x!, 0) / ns.length, y: ns.reduce((a, n) => a + n.y!, 0) / ns.length, z: ns.reduce((a, n) => a + n.z!, 0) / ns.length };
  }

  G.backgroundColor("#000000")
    .showNavInfo(false)
    .enableNodeDrag(false)
    .cooldownTicks(0) // frozen right after the warm-up: no simulation while the page is open
    .nodeId("id")
    .nodeThreeObject(makeNode)
    .nodeLabel(() => "")
    // every object exists once per data set; visibility, colour and opacity are set by hand afterwards, so a selection
    // never re-digests all links (a digest would also show them all at once)
    .nodeVisibility(() => true)
    .linkOpacity(1)
    .linkWidth(0)
    .linkVisibility(() => true)
    .linkMaterial((l: GLink) => linkMat(l.e))
    .linkDirectionalParticles(0)
    .linkDirectionalParticleWidth(2)
    .linkDirectionalParticleColor(() => "#fff4e0")
    .linkHoverPrecision(lite ? 2 : 1)
    // the raycaster ignores `visible`: hidden stars and links must not be clickable
    .onNodeClick((n: GNode) => ((n.vis ?? 0) > 0.5 ? P().onNode(n.i) : undefined))
    .onLinkClick((l: GLink) => (linkMats.get(l.e)?.visible ? P().onPair(pairKey(idOf(l.source), idOf(l.target))) : undefined))
    .onNodeHover((m: GNode | null) => {
      const n = m && (m.vis ?? 0) > 0.5 ? m : null;
      hoverNode = n;
      host.style.cursor = n ? "pointer" : "";
      if (!n) tip.style.display = "none";
    })
    .onBackgroundClick((ev: MouseEvent) => {
      const d = dustAt(ev.clientX, ev.clientY);
      if (d) {
        // phones have no hover: a tap shows the star's tooltip for a moment and opens its relation
        mouse = { x: ev.clientX, y: ev.clientY };
        showTip(dustText(d));
        window.setTimeout(() => (tip.style.display = "none"), 2500);
        P().onPair(pairKey(E[d.edge].s, E[d.edge].t));
      } else if (sector) focusSector(null);
      else P().onEmpty();
    });

  // layout: sector clusters on a sphere around the hole (Nam's shellForce, charge and link strengths)
  const shell = () => {
    let ns: GNode[] = [];
    const f = (alpha: number) => {
      for (const n of ns) {
        const c = n.sector ? centers[n.sector] : null;
        if (c) {
          n.vx! += (c.x - n.x!) * 0.2 * alpha; n.vy! += (c.y - n.y!) * 0.2 * alpha; n.vz! += (c.z - n.z!) * 0.2 * alpha;
        }
        const d = Math.hypot(n.x!, n.y!, n.z!) || 1;
        if (d < 165) {
          const k = ((165 - d) * 0.12 * alpha) / d;
          n.vx! += n.x! * k; n.vy! += n.y! * k; n.vz! += n.z! * k;
        }
      }
    };
    f.initialize = (x: GNode[]) => (ns = x);
    return f;
  };
  G.d3Force("shell", shell());
  G.d3Force("charge").strength((n: GNode) => (n.t48 ? -70 : -18));
  const both48 = (l: GLink) => N[idOf(l.source)].t48 && N[idOf(l.target)].t48;
  G.d3Force("link").distance((l: GLink) => (both48(l) ? 70 : 16)).strength((l: GLink) => (both48(l) ? 0.03 : 0.3));

  const scene: THREE.Scene = G.scene();

  // ---------- evidence dust + constellation lines (one star per evidence item, around its listed ticker) ----------
  const dustGeo = new THREE.BufferGeometry(), lineGeo = new THREE.BufferGeometry();
  // motion uniforms shared by every patched material: uT = motion clock (s), uAmp = 0..1 (eased to 0 while focused)
  const motion = { uT: { value: 0 }, uAmp: { value: 1 }, uNow: { value: 0 } }; // uNow = real seconds, drives reveal fades
  // evidence stars orbit their spot a little; the constellation lines get the SAME offset, so they stay on the dots
  const orbit = (mat: THREE.Material, key: string) => {
    mat.onBeforeCompile = (sh) => {
      sh.uniforms.uT = motion.uT;
      sh.uniforms.uAmp = motion.uAmp;
      sh.uniforms.uNow = motion.uNow;
      // aFade = (start s, 1 shown / 0 hidden): evidence of a selected relation fades in (staggered), the rest fades out
      sh.vertexShader = "attribute vec4 aOrb;\nattribute vec2 aFade;\nuniform float uT;\nuniform float uAmp;\nuniform float uNow;\n" + sh.vertexShader
        .replace(
          "#include <begin_vertex>",
          "#include <begin_vertex>\n  float oa = aOrb.x + uT * aOrb.y;\n  transformed += uAmp * aOrb.z * vec3(cos(oa), 0.5 * sin(1.3 * oa + aOrb.w), sin(oa));",
        )
        .replace(
          "#include <color_vertex>",
          "#include <color_vertex>\n  float fp = clamp((uNow - aFade.x) / 0.45, 0.0, 1.0);\n  vColor.rgb *= aFade.y > 0.5 ? fp : 1.0 - fp;",
        );
    };
    mat.customProgramCacheKey = () => key;
    return mat;
  };
  const dustPts = new THREE.Points(dustGeo, orbit(new THREE.PointsMaterial({ map: starTex, size: 1.7, vertexColors: true, color: 0xfff0dc, transparent: true, opacity: 0.75, depthWrite: false, blending: THREE.AdditiveBlending }), "kg-dust"));
  dustPts.frustumCulled = false;
  scene.add(dustPts);
  const lineMat = orbit(new THREE.LineBasicMaterial({ vertexColors: true, transparent: true, opacity: Math.min(1, edgeA * 1.3), depthWrite: false }), "kg-dust-lines");
  const lines = new THREE.LineSegments(lineGeo, lineMat);
  lines.frustumCulled = false;
  scene.add(lines);
  let off = new Float32Array(0), shown = 0;

  function placeDust() {
    const pos = dustGeo.getAttribute("position") as THREE.BufferAttribute | undefined;
    if (!pos) return;
    for (let k = 0; k < dust.length; k++) {
      const n = byId(anchor[k]);
      if (n?.x !== undefined) pos.setXYZ(k, n.x + off[k * 3], n.y! + off[k * 3 + 1], n.z! + off[k * 3 + 2]);
    }
    pos.needsUpdate = true;
  }
  function rebuildDust() {
    shown = dustUntil(dust, P().t);
    dustGeo.setDrawRange(0, shown);
    const fade = dustGeo.getAttribute("aFade") as THREE.BufferAttribute | undefined;
    if (!fade) return;
    // reveal: only evidence of drawn relations; write the attribute only where the state changes
    const now = motion.uNow.value, origin = focusPoint();
    let changed = false;
    for (let k = 0; k < dust.length; k++) {
      const want = selSet.has(dust[k].edge) ? 1 : 0;
      if (fade.getY(k) === want) continue;
      const n = byId(anchor[k]);
      const delay = want && origin && n?.x !== undefined ? Math.min(STAGGER, Math.hypot(n.x - origin.x, n.y! - origin.y, n.z! - origin.z) * 2) / 1000 : 0;
      fade.setXY(k, P().reducedMotion ? -10 : now + delay, want);
      changed = true;
    }
    if (changed) fade.needsUpdate = true;
    // constellation lines stay off: with relations drawn per selection they only cluttered the view (reference clip_3)
    lineGeo.setIndex([]);
  }

  // ---------- black hole ("VN48", decorative) + occluder + swirl, smoke, far stars, comets ----------
  const bh = makeBlackHole({ rs: RS, rb: 7, rout: 6, gain: 0.6, lite });
  (bh.mesh.material as THREE.ShaderMaterial).depthTest = false; // the occluder below must not cut the hole's own quad
  scene.add(bh.mesh);
  // depth-only sphere just inside the shadow: rendered first (opaque pass), so dust, halo grains and stars behind the hole
  // are hidden instead of showing through the black shadow
  const occluder = new THREE.Mesh(new THREE.SphereGeometry(RS * 2.45, 32, 16), new THREE.MeshBasicMaterial({ colorWrite: false }));
  occluder.renderOrder = -1;
  scene.add(occluder);
  // accretion swirl: each grain orbits Keplerian (angular speed ~ r^-1.5, inner faster) and spirals inward, then respawns at
  // the rim at a new angle. Positions come from attributes + uT in the vertex shader: no per-frame JavaScript over grains.
  // Angle = closed-form integral of w(r(l)) dl along the inflow, so it is smooth. Like the reference "second brain" clip:
  // a dense halo hugging the hole (just outside the photon ring ~17 to ~4x the shadow) and a sparse outer part.
  // K = 1.6 rs^1.5: the same angular speed as the disk shader at that radius, so halo and disk turn as one object
  const kepler = 1.6 * RS ** 1.5;
  const SWIRL = [
    { ri: RS * 3.4, ro: RS * 7.8, cycle: 120, k: kepler, n: lite ? 3000 : 9000, size: 1.1, color: 0xffdcb0, opacity: 0.7, h: [2, 0.07] },
    { ri: RS * 7.8, ro: RS * 11, cycle: 240, k: kepler, n: lite ? 400 : 1000, size: 1.2, color: 0xd9c7ad, opacity: 0.45, h: [6, 0.12] },
  ];
  for (const sw of SWIRL) {
    const n = sw.n, seed = new Float32Array(n * 4);
    for (let i = 0; i < n; i++) seed.set([Math.random() * 6.283, Math.random(), Math.random() - 0.5, 0], i * 4); // angle0, phase, height
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(n * 3), 3)); // overwritten in the shader
    g.setAttribute("aSeed", new THREE.BufferAttribute(seed, 4));
    const mat = new THREE.PointsMaterial({ map: starTex, size: sw.size, color: sw.color, transparent: true, opacity: sw.opacity, depthWrite: false, blending: THREE.AdditiveBlending });
    mat.onBeforeCompile = (sh) => {
      sh.uniforms.uT = motion.uT;
      sh.vertexShader = `attribute vec4 aSeed;\nuniform float uT;\nvarying float vFade;\n` + sh.vertexShader
        .replace("#include <begin_vertex>", `
  const float RO = ${sw.ro.toFixed(1)}, RI = ${sw.ri.toFixed(1)}, D = RO - RI, CYCLE = ${sw.cycle.toFixed(1)}, K = ${sw.k.toFixed(1)};
  float cyc = aSeed.y + uT / CYCLE, life = fract(cyc);
  float r = RO - D * life;
  float ang = aSeed.x + mod(floor(cyc), ${(WRAP / sw.cycle).toFixed(1)}) * 2.39996 - (K * CYCLE) * (2.0 / D) * (inversesqrt(r) - inversesqrt(RO));
  vec3 transformed = vec3(r * cos(ang), aSeed.z * (${sw.h[0].toFixed(1)} + r * ${sw.h[1].toFixed(2)}), r * sin(ang));
  vFade = smoothstep(0.0, 0.06, life) * (1.0 - smoothstep(0.9, 1.0, life));`)
        .replace("gl_PointSize = size;", "gl_PointSize = size * vFade;");
      sh.fragmentShader = "varying float vFade;\n" + sh.fragmentShader;
    };
    mat.customProgramCacheKey = () => `kg-swirl-${sw.ri}-${sw.ro}`;
    const pts = new THREE.Points(g, mat);
    pts.frustumCulled = false;
    scene.add(pts);
  }
  for (let i = 0; i < (lite ? 10 : 22); i++) {
    const s = sprite(smokeTex, 0x6a6c72, 0.1 + Math.random() * 0.12, 1100 + Math.random() * 1200, undefined, false);
    s.position.copy(new THREE.Vector3().randomDirection().multiplyScalar(1500 + Math.random() * 700));
    s.material.rotation = Math.random() * 6.28;
    scene.add(s);
  }
  {
    const n = lite ? 2000 : 4000, p = new Float32Array(n * 3), v = new THREE.Vector3();
    for (let i = 0; i < n; i++) {
      v.randomDirection().multiplyScalar(1600 + Math.random() * 1800);
      p.set([v.x, v.y, v.z], i * 3);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(p, 3));
    scene.add(new THREE.Points(g, new THREE.PointsMaterial({ color: 0xc8ccd6, size: 1.2, sizeAttenuation: false, transparent: true, opacity: 0.5 })));
  }
  // comets: long thin arcs on big great circles (R 300-1000, the camera sits at ~760, so some sweep past it), like the
  // reference clip. The tail is laid out in the vertex shader from aK (0 head .. 1 tail end) and the head angle; only the
  // head sprite is placed in JS (one per comet). Speed = 2*pi*m / WRAP, so the clock wrap never makes a comet jump.
  const TAIL = 200;
  type Comet = { a0: number; speed: number; R: number; head: THREE.Sprite };
  const tailK = new Float32Array(TAIL), tailCol = new Float32Array(TAIL * 3);
  for (let k = 0; k < TAIL; k++) {
    tailK[k] = k / (TAIL - 1);
    tailCol.fill((1 - k / TAIL) ** 1.8 * 0.95, k * 3, k * 3 + 3);
  }
  const comets: Comet[] = Array.from({ length: lite ? 6 : 12 }, (_, i) => {
    const R = 300 + Math.random() * 700, span = 1.4 + Math.random() * 1.2;
    const speed = ((2 * Math.PI * (40 + Math.floor(Math.random() * 40))) / WRAP) * (i % 2 ? -1 : 1);
    const a0 = Math.random() * 6.28;
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(TAIL * 3), 3)); // overwritten in the shader
    g.setAttribute("aK", new THREE.BufferAttribute(tailK, 1));
    g.setAttribute("color", new THREE.BufferAttribute(tailCol, 3));
    const mat = new THREE.LineBasicMaterial({ vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false });
    mat.onBeforeCompile = (sh) => {
      sh.uniforms.uT = motion.uT;
      sh.uniforms.uC = { value: new THREE.Vector4(a0, speed, R, span) };
      sh.vertexShader = "attribute float aK;\nuniform float uT;\nuniform vec4 uC;\n" + sh.vertexShader.replace(
        "#include <begin_vertex>",
        "  float ca = uC.x + uC.y * uT - sign(uC.y) * aK * uC.w;\n  vec3 transformed = vec3(uC.z * cos(ca), 0.0, uC.z * sin(ca));",
      );
    };
    mat.customProgramCacheKey = () => "kg-comet";
    const tail = new THREE.Line(g, mat);
    tail.frustumCulled = false;
    const head = sprite(starTex, 0xffffff, 1, 7 + R / 150);
    const grp = new THREE.Group();
    grp.rotation.set((Math.random() - 0.5) * 2.2, Math.random() * 6.28, (Math.random() - 0.5) * 1.2);
    grp.add(tail, head);
    scene.add(grp);
    return { a0, speed, R, head };
  });

  const bloom = new UnrealBloomPass(new THREE.Vector2(wrap.clientWidth, wrap.clientHeight), P().reducedMotion ? GLOW : 0, 0.45, 0.32); // ramps up to GLOW during the intro
  if (lite) {
    const setSize = bloom.setSize.bind(bloom);
    bloom.setSize = (w: number, h: number) => setSize(Math.round(w / 2), Math.round(h / 2)); // half-resolution glow on phones
  }
  G.postProcessingComposer().addPass(bloom);

  // ---------- HTML labels: sector names (click = focus the sector), tickers around a focus ----------
  const v3 = new THREE.Vector3();
  const toScreen = (x: number, y: number, z: number) => {
    v3.set(x, y, z).project(G.camera());
    return { x: ((v3.x + 1) / 2) * wrap.clientWidth, y: ((1 - v3.y) / 2) * wrap.clientHeight, ok: v3.z < 1 };
  };
  const secEls = new Map(sectors.map((g) => {
    const d = document.createElement("button");
    d.type = "button";
    d.className = "absolute -translate-x-1/2 -translate-y-1/2 whitespace-nowrap px-2 py-1 text-center transition-opacity duration-300";
    d.onclick = () => focusSector(g);
    labelBox.appendChild(d);
    return [g, d] as const;
  }));
  const tickEls = new Map<number, HTMLDivElement>();
  const tickLabel = (i: number) => {
    let d = tickEls.get(i);
    if (!d) {
      d = document.createElement("div");
      d.className = N[i].t48 ? "absolute -translate-x-1/2 -translate-y-[160%] whitespace-nowrap text-[11px] font-semibold text-white [text-shadow:0_0_6px_#000]" : "absolute -translate-x-1/2 -translate-y-[160%] whitespace-nowrap text-[10px] text-white/60 [text-shadow:0_0_6px_#000]";
      d.textContent = N[i].t48 ? N[i].id : shortName(N[i].label);
      labelBox.appendChild(d);
      tickEls.set(i, d);
    }
    return d;
  };
  let secOrder = sectors, secSize = new Map<string, [number, number]>();
  function sectorText() {
    const ev = new Map<string, number>(), tick = new Map<string, number>();
    for (let k = 0; k < shown; k++) {
      const s = N[anchor[k]].sector;
      if (s) ev.set(s, (ev.get(s) ?? 0) + 1);
    }
    for (const n of N) if (n.t48 && n.sector) tick.set(n.sector, (tick.get(n.sector) ?? 0) + 1);
    for (const [g, el] of secEls) {
      const name = document.createElement("b");
      name.className = "block text-[11px] font-semibold text-white [text-shadow:0_0_8px_#000]";
      name.textContent = graph.sectors[g];
      const count = document.createElement("span");
      count.className = "text-[10px] text-white/55";
      count.textContent = compact ? "" : `${tick.get(g) ?? 0} mã · ${(ev.get(g) ?? 0).toLocaleString("vi-VN")} bằng chứng`;
      el.replaceChildren(name, count);
      el.setAttribute("aria-label", `Xem ngành ${graph.sectors[g]}`);
    }
    // busiest sectors first: when two labels collide the smaller sector is skipped (as the 2D canvas does)
    secOrder = [...sectors].sort((a, b) => (ev.get(b) ?? 0) - (ev.get(a) ?? 0));
    secSize = new Map(sectors.map((g) => [g, [secEls.get(g)!.offsetWidth, secEls.get(g)!.offsetHeight]]));
  }
  const centroid = (g: string) => {
    const ns = gnodes.filter((n) => n.sector === g && n.x !== undefined);
    return ns.reduce((a, n) => ({ x: a.x + n.x! / ns.length, y: a.y + n.y! / ns.length, z: a.z + n.z! / ns.length }), { x: 0, y: 0, z: 0 });
  };

  // ---------- tooltip (mouse hover; a tap shows it for a moment) ----------
  let hoverNode: GNode | null = null, mouse = { x: -1, y: -1 };
  const ray = new THREE.Raycaster();
  ray.params.Points = { threshold: lite ? 4 : 2.2 };
  function dustAt(cx: number, cy: number): Dust | null {
    const r = renderer.domElement.getBoundingClientRect();
    ray.setFromCamera(new THREE.Vector2(((cx - r.left) / r.width) * 2 - 1, -((cy - r.top) / r.height) * 2 + 1), G.camera());
    const hit = ray.intersectObject(dustPts).find((h) => h.index! < shown && selSet.has(dust[h.index!].edge));
    return hit ? dust[hit.index!] : null;
  }
  const dustText = (d: Dust) => {
    const e = E[d.edge];
    return `Bằng chứng: ${nameOf(e.s)}–${nameOf(e.t)} ${TYPES[e.type].label.toLowerCase()} · ${d.mech ?? "BCTC, chưa kiểm"} · ${viDate(d.d)}`;
  };
  const showTip = (text: string) => {
    const r = wrap.getBoundingClientRect();
    tip.textContent = text;
    const appearing = tip.style.display !== "block";
    Object.assign(tip.style, { display: "block", left: `${Math.min(mouse.x - r.left + 14, r.width - 60)}px`, top: `${mouse.y - r.top + 12}px` });
    if (appearing && !P().reducedMotion) animate(tip, { opacity: [0, 1] }, { duration: 0.15 }); // one-shot fade in
  };
  const onMove = (ev: PointerEvent) => {
    if (ev.pointerType !== "mouse") return;
    mouse = { x: ev.clientX, y: ev.clientY };
    if (hoverNode) return;
    const d = dustAt(ev.clientX, ev.clientY);
    if (d) showTip(dustText(d));
    else tip.style.display = "none";
  };
  renderer.domElement.addEventListener("pointermove", onMove);

  // ---------- camera ----------
  const ctl = G.controls();
  // the camera never goes below the disk plane (user's pick, sample 8): crossing it flips the lensed arc top <-> bottom
  // within a few degrees. Floor = 2.5° above the plane as seen from the hole; HOME sits at ~2.9°. The allowed region is
  // a cone, so a straight camera tween between two allowed points stays allowed.
  const FLOOR = Math.tan(THREE.MathUtils.degToRad(2.5));
  const aboveDisk = <V extends { x: number; y: number; z: number }>(v: V) => {
    v.y = Math.max(v.y, FLOOR * Math.hypot(v.x, v.z));
    return v;
  };
  ctl.addEventListener("change", () => aboveDisk(G.camera().position));
  const HOME = () => ({ x: 0, y: 38, z: 760 * Math.max(1, 0.9 / (wrap.clientWidth / Math.max(1, wrap.clientHeight))) });
  const ms = () => (P().reducedMotion ? 0 : 1);
  const setSpin = (on: boolean) => {
    ctl.autoRotate = on && !P().reducedMotion;
    ctl.autoRotateSpeed = 0.3;
    ui.onSpin(ctl.autoRotate);
  };
  let motionOn = !P().reducedMotion; // the ⏸ button pauses it with the rotation; a drag only stops the rotation
  const stopSpin = () => setSpin(false);
  renderer.domElement.addEventListener("pointerdown", stopSpin);
  function flyTo(p: { x: number; y: number; z: number }, dist: number) {
    // look from the side, so the black hole sits beside the target instead of right behind it (Nam's choice)
    setSpin(false);
    const d = new THREE.Vector3(p.x, p.y, p.z).normalize();
    const side = new THREE.Vector3().crossVectors(d, new THREE.Vector3(0, 1, 0));
    if (side.lengthSq() < 1e-4) side.set(1, 0, 0);
    side.normalize();
    // mostly sideways (a little outward and up): the hole sits off to one side, not behind the links
    const c = new THREE.Vector3(p.x, p.y, p.z).addScaledVector(side, dist * 0.92).addScaledVector(d, dist * 0.3);
    c.y += dist * 0.22;
    aboveDisk(c); // stars below the plane are looked at from above
    G.cameraPosition({ x: c.x, y: c.y, z: c.z }, p, 1600 * ms());
  }
  /** Fly so these stars all fit in view: distance from their bounding sphere, at least 320 (the hole stays small). */
  function frameStars(ids: number[]) {
    const ns = ids.map((i) => byId(i)).filter((n): n is GNode => n?.x !== undefined);
    if (!ns.length) return;
    const c = { x: 0, y: 0, z: 0 };
    for (const n of ns) {
      c.x += n.x! / ns.length;
      c.y += n.y! / ns.length;
      c.z += n.z! / ns.length;
    }
    const r = Math.max(...ns.map((n) => Math.hypot(n.x! - c.x, n.y! - c.y, n.z! - c.z)));
    const cam = G.camera() as THREE.PerspectiveCamera, aspect = Math.min(1, wrap.clientWidth / Math.max(1, wrap.clientHeight));
    const fit = (r * 1.25) / Math.tan(THREE.MathUtils.degToRad(cam.fov / 2)) / aspect;
    flyTo(c, Math.max(320, fit));
  }
  const goHome = () => {
    G.cameraPosition(HOME(), { x: 0, y: 0, z: 0 }, 1500 * ms());
    later(() => setSpin(true), 1600 * ms());
  };
  function focusSector(g: string | null) {
    sector = g;
    ui.onSector(g);
    if (g && (P().focus !== null || P().pair)) P().onEmpty(); // a sector replaces a ticker focus, as in Nam's page (applied on the next restyle)
    restyle();
    if (g) frameStars(set.nodes.filter((i) => N[i].t48 && N[i].sector === g));
  }

  // ---------- per frame (only while visible and on screen) ----------
  let raf = 0, running = false, frames = 0, fpsT = performance.now();
  const camUp = new THREE.Vector3();
  let last = performance.now(), mt = 0, amp = 1;
  const tStart = performance.now();
  function frame() {
    const t = performance.now(), still = P().reducedMotion, dt = Math.min(0.1, (t - last) / 1000);
    last = t;
    // relative motion (the camera already turns): runs only when not reduced and not paused with ⏸
    const moving = motionOn && !still;
    if (moving) mt = (mt + dt) % WRAP;
    motion.uT.value = mt;
    // stars float and dust orbits ease to 0 while a ticker, relation or sector is focused, or the camera is close
    const close = G.camera().position.distanceTo(ctl.target) < 260;
    amp = THREE.MathUtils.damp(amp, moving && !near && !close ? 1 : 0, 3, dt);
    motion.uAmp.value = amp;
    motion.uNow.value = (t - tStart) / 1000;
    const cam = G.camera() as THREE.PerspectiveCamera, cp0 = cam.position;
    const fovK = 2 * Math.tan(THREE.MathUtils.degToRad(cam.fov / 2)); // frame height per unit of distance
    for (const n of gnodes) {
      if (!n.core || !n.obj) continue;
      // fade in / out with the selection (unlisted entities and stars of hidden relations)
      const want = visNodes.has(n.i) ? 1 : 0;
      n.vis = still ? want : THREE.MathUtils.damp(n.vis ?? want, want, 9, dt);
      n.obj.visible = n.vis > 0.01;
      if (!n.obj.visible) continue;
      // star-like twinkle, each star at its own pace
      const on = inFocus(n.i), tw = still ? 1 : 1 + 0.22 * Math.sin(t / (420 + n.ph! * 90) + n.ph!);
      n.core.material.opacity = (on ? (n.t48 ? 1 : 0.75) : 0.06) * n.vis;
      // never let a star fill the frame up close: on-screen size capped at ~7% of the frame height
      const cap = 0.07 * fovK * Math.hypot(cp0.x - n.x!, cp0.y - n.y!, cp0.z - n.z!);
      // gentle float of the sprites inside the node group; n.x/y/z (links, labels, picking, fly-to) never move
      const f = amp * (n.t48 ? 1.6 : 1.1);
      n.core.position.set(f * Math.sin(mt * 0.4 + n.ph!), f * Math.cos(mt * 0.33 + n.ph! * 1.3), f * Math.sin(mt * 0.27 + n.ph! * 0.7));
      const fl = Math.max(0, ((nodeFlash.get(n.i) ?? 0) - t) / FLASH); // 1 -> 0 after a new relation of this star
      if (!fl) nodeFlash.delete(n.i);
      n.core.scale.setScalar(Math.min(n.r! * 2.4 * (1 + 1.5 * fl), cap * 0.35));
      if (n.spark) {
        n.spark.position.copy(n.core.position);
        n.spark.material.opacity = (on ? Math.min(1, 0.8 * tw + fl) : 0.03) * n.vis;
        n.spark.scale.setScalar(Math.min(n.r! * 7 * tw * (1 + 2 * fl), cap));
      }
    }
    // relations being drawn or hidden: only those, never every link
    for (const [e, f] of fading) {
      const m = linkMats.get(e);
      if (!m) {
        fading.delete(e);
        continue;
      }
      const p = still ? 1 : Math.min(1, Math.max(0, (t - f.t0) / (f.dir > 0 ? LINK_IN : LINK_OUT)));
      const a = f.dir > 0 ? p : 1 - p;
      m.opacity = baseAlpha() * a;
      m.visible = a > 0.001;
      if (p >= 1) fading.delete(e);
    }
    bh.update(G.camera(), mt, 0); // no precession: shadow, golden ring and halo stay one object
    for (const c of comets) {
      const a = c.a0 + c.speed * mt; // same formula as the tail shader
      c.head.position.set(c.R * Math.cos(a), 0, c.R * Math.sin(a));
    }
    const tickerFocus = P().focus !== null || Boolean(P().pair);
    camUp.set(0, 1, 0).applyQuaternion(G.camera().quaternion).multiplyScalar(-58);
    const hp = toScreen(camUp.x, camUp.y, camUp.z), hubOn = hp.ok && !near;
    const placed: [number, number, number, number][] = [];
    if (compact && hubOn) {
      const w = ui.hub.offsetWidth || 60, h = ui.hub.offsetHeight || 44; // the button is centred on x, top at y
      placed.push([hp.x - w / 2 - 4, hp.y - 4, hp.x + w / 2 + 4, hp.y + h + 4]);
    }
    for (const g of secOrder) {
      const el = secEls.get(g)!, c = centroid(g), p = toScreen(c.x, c.y + 26, c.z);
      let show = p.ok && !tickerFocus && (!sector || sector === g);
      if (show && compact) {
        // phone: skip a label that would overlap one already shown (desktop keeps them all, as Nam)
        const [w, h] = secSize.get(g) ?? [0, 0], box: [number, number, number, number] = [p.x - w / 2, p.y - h / 2, p.x + w / 2, p.y + h / 2];
        const clipped = box[0] < 0 || box[2] > wrap.clientWidth || box[1] < 0 || box[3] > wrap.clientHeight;
        if (clipped || placed.some((o) => box[0] < o[2] && box[2] > o[0] && box[1] < o[3] && box[3] > o[1])) show = false;
        else placed.push(box);
      }
      el.style.opacity = show ? "1" : "0";
      el.style.pointerEvents = show ? "auto" : "none";
      el.style.left = `${p.x}px`;
      el.style.top = `${p.y}px`;
    }
    const want = new Set<number>();
    if (near) {
      let ext = 0;
      for (const i of near) if (act.nodes.has(i) && (N[i].t48 || (tickerFocus && ext++ < 40))) want.add(i);
    }
    for (const [i, el] of tickEls) if (!want.has(i)) el.style.display = "none";
    for (const i of want) {
      const n = byId(i);
      if (n?.x === undefined) continue;
      const el = tickLabel(i), p = toScreen(n.x, n.y!, n.z!);
      el.style.display = p.ok ? "" : "none";
      el.style.left = `${p.x}px`;
      el.style.top = `${p.y}px`;
    }
    ui.hub.style.left = `${hp.x}px`;
    ui.hub.style.top = `${hp.y}px`;
    ui.hub.style.display = hubOn ? "" : "none";
    if (hoverNode) {
      const n = N[hoverNode.i];
      showTip(`${n.t48 ? `${n.id} · ${graph.sectors[n.sector ?? ""] ?? ""}` : `${n.label} · thực thể ngoài sàn`} · ${act.deg.get(hoverNode.i) ?? 0} quan hệ`);
    }
    frames++;
    if (t - fpsT > 1000) {
      ui.fps.textContent = String(Math.round((frames * 1000) / (t - fpsT)));
      frames = 0;
      fpsT = t;
    }
    raf = requestAnimationFrame(frame);
  }
  let visible = !document.hidden, onScreen = true;
  const sync = () => {
    const go = visible && onScreen;
    if (go === running) return;
    running = go;
    if (go) {
      G.resumeAnimation();
      raf = requestAnimationFrame(frame);
    } else {
      G.pauseAnimation(); // hidden tab or scrolled away: no GPU work at all
      cancelAnimationFrame(raf);
    }
  };
  const onVis = () => {
    visible = !document.hidden;
    sync();
  };
  document.addEventListener("visibilitychange", onVis);
  const io = new IntersectionObserver(([e]) => {
    onScreen = e.isIntersecting;
    sync();
  });
  io.observe(wrap);
  const ro = new ResizeObserver(() => G.width(wrap.clientWidth).height(wrap.clientHeight));
  ro.observe(wrap);
  G.width(wrap.clientWidth).height(wrap.clientHeight);
  const release = holdBackground();

  // ---------- data ----------
  let started = false;
  let glowTween: { stop: () => void } | null = null;
  G.onEngineStop(() => {
    placeDust();
    if (started) return;
    started = true;
    if (P().reducedMotion) G.cameraPosition(HOME(), { x: 0, y: 0, z: 0 });
    else {
      // intro: glide in from far away once the stars have positions, then spin slowly (Nam's)
      G.cameraPosition({ x: 0, y: 500, z: 2600 }, { x: 0, y: 0, z: 0 });
      glowTween = animate(0, GLOW, { duration: 4, ease: "easeOut", onUpdate: (v) => (bloom.strength = v) }); // one-shot, not per frame
      later(() => {
        G.cameraPosition(HOME(), { x: 0, y: 0, z: 0 }, 3500);
        later(() => setSpin(true), 3600);
      }, 500);
    }
    if (P().focus !== null) restyle(true, true);
  });

  function setData(ext: boolean) {
    set = galaxySet(graph, ext);
    dust = dustOf(graph, set.edges, ext);
    evCount.clear();
    for (const d of dust) for (const i of [E[d.edge].s, E[d.edge].t]) evCount.set(i, (evCount.get(i) ?? 0) + 1);
    anchor = dust.map((p) => {
      const a = E[p.edge].s, b = E[p.edge].t;
      return N[a].t48 && (!N[b].t48 || Math.random() < 0.5) ? a : N[b].t48 ? b : a;
    });
    off = new Float32Array(dust.length * 3);
    const v = new THREE.Vector3();
    for (let k = 0; k < dust.length; k++) {
      v.randomDirection().multiplyScalar(6 + Math.random() ** 0.7 * 30);
      off.set([v.x, v.y, v.z], k * 3);
    }
    const pos = new THREE.BufferAttribute(new Float32Array(dust.length * 3), 3), col = new THREE.BufferAttribute(new Float32Array(dust.length * 3).fill(1), 3);
    dustGeo.setAttribute("position", pos);
    dustGeo.setAttribute("color", col);
    lineGeo.setAttribute("position", pos);
    lineGeo.setAttribute("color", col);
    const orb = new Float32Array(dust.length * 4); // phase, speed (rad/s), radius, wobble
    for (let k = 0; k < dust.length; k++) orb.set([Math.random() * 6.283, (0.15 + Math.random() * 0.35) * (Math.random() < 0.5 ? -1 : 1), 1 + Math.random() * 2.5, Math.random() * 6.283], k * 4);
    const orbAttr = new THREE.BufferAttribute(orb, 4);
    dustGeo.setAttribute("aOrb", orbAttr);
    lineGeo.setAttribute("aOrb", orbAttr);
    const fadeAttr = new THREE.BufferAttribute(new Float32Array(dust.length * 2).fill(-10), 2); // all hidden: (long ago, 0)
    for (let k = 0; k < dust.length; k++) fadeAttr.setY(k, 0);
    dustGeo.setAttribute("aFade", fadeAttr);
    lineGeo.setAttribute("aFade", fadeAttr);
    for (const m of linkMats.values()) m.dispose();
    linkMats.clear();
    fading.clear();
    selSet = new Set();
    // start every star near its sector (an entity near its first ticker): the warm-up only has to settle it
    const first = new Map<number, number>();
    for (const i of set.edges) {
      const { s, t } = E[i];
      if (N[s].t48 && !first.has(t)) first.set(t, s);
      if (N[t].t48 && !first.has(s)) first.set(s, t);
    }
    gnodes = set.nodes.map((i) => {
      const n = N[i], home = n.sector ?? (first.has(i) ? N[first.get(i)!].sector : null);
      const c = (home && centers[home]) || { x: 0, y: 0, z: 300 };
      return { id: i, i, t48: Boolean(n.t48), sector: n.sector, x: c.x + (Math.random() - 0.5) * 60, y: c.y + (Math.random() - 0.5) * 60, z: c.z + (Math.random() - 0.5) * 60 };
    });
    gIndex = new Map(gnodes.map((n, k) => [n.i, k]));
    glinks = set.edges.map((e) => ({ e, source: E[e].s, target: E[e].t }));
    linkObj = new Map(glinks.map((l) => [l.e, l]));
    const heavy = gnodes.length > 600;
    G.warmupTicks(lite ? (heavy ? 60 : 160) : heavy ? 160 : 320); // Nam: 320 for ~250 nodes; less on phones / 1,896 nodes
    linkOn = new Set();
    restyle(false);
    G.graphData({ nodes: gnodes, links: glinks });
  }

  let lastFocus: number | null = null, lastPair = "";
  function restyle(refresh = true, fly = false) {
    const { t, types, focus, pair } = P();
    const pk = pair ? pairKey(...pair) : "";
    const newPair = Boolean(pk) && pk !== lastPair;
    if (sector && ((focus !== null && focus !== lastFocus) || (pk && pk !== lastPair))) {
      sector = null; // a newly picked ticker or relation replaces the sector focus
      ui.onSector(null);
    }
    lastPair = pk;
    act = activeAt(graph, set.edges, t, types);
    const before = linkOn;
    linkOn = new Set(act.links);
    if (focus !== null) {
      near = new Set([focus]);
      for (const e of act.links) {
        if (E[e].s === focus) near.add(E[e].t);
        if (E[e].t === focus) near.add(E[e].s);
      }
    } else if (pair) near = new Set(pair);
    else if (sector) {
      near = new Set(set.nodes.filter((i) => N[i].sector === sector));
      for (const e of act.links) {
        if (N[E[e].s].sector === sector) near.add(E[e].t);
        if (N[E[e].t].sector === sector) near.add(E[e].s);
      }
    } else near = null;
    // links are hidden by default; a selection draws its own (galaxy.selectedEdges), staggered outward from the focus
    const next = new Set(selectedEdges(graph, act.links, { focus, pair, sector }));
    const nowMs = performance.now(), origin = focusPoint();
    const ends = (e: number) => [byId(E[e].s), byId(E[e].t)];
    for (const e of next)
      if (!selSet.has(e)) {
        const m = linkMat(e);
        m.color.copy(tint(TYPES[E[e].type].color, 0.35));
        const far = origin ? Math.max(...ends(e).map((n) => (n?.x === undefined ? 0 : Math.hypot(n.x - origin.x, n.y! - origin.y, n.z! - origin.z)))) : 0;
        fading.set(e, { t0: nowMs + Math.min(STAGGER, far * 2), dir: 1 });
      }
    for (const e of selSet) if (!next.has(e)) fading.set(e, { t0: nowMs, dir: -1 });
    selSet = next;
    visNodes = new Set(set.nodes.filter((i) => N[i].t48));
    for (const e of selSet) visNodes.add(E[e].s).add(E[e].t);
    rebuildDust();
    sectorText();
    ui.onChange();
    if (!refresh) return;
    // a few sparks run along relations that just appeared (time slider / play) and are drawn, as in Nam's page
    const fresh = before.size ? act.links.filter((e) => !before.has(e) && selSet.has(e)) : [];
    if (!P().reducedMotion && fresh.length && fresh.length < 80) {
      // a new relation lights up in its type colour, its two stars swell, and sparks run along it
      const until = performance.now() + FLASH;
      for (const e of fresh) {
        flashUntil.set(e, until);
        nodeFlash.set(E[e].s, until);
        nodeFlash.set(E[e].t, until);
        linkMat(e).color.copy(tint(TYPES[E[e].type].color, 0.85));
      }
      later(() => {
        for (const e of fresh)
          if ((flashUntil.get(e) ?? 0) <= performance.now()) {
            flashUntil.delete(e);
            linkMat(e).color.copy(tint(TYPES[E[e].type].color, 0.35));
          }
      }, FLASH + 50);
      later(() => fresh.forEach((e) => {
        for (let i = 0; i < 4; i++) later(() => linkObj.get(e) && G.emitParticle(linkObj.get(e)), i * 150);
      }), 60);
    }
    const fn = focus !== null ? byId(focus) : null;
    // a picked star: frame it with every star its drawn relations reach; a relation (edge, evidence star, tour): its two ends
    if (fn?.x !== undefined && (focus !== lastFocus || fly)) frameStars([...visNodes].filter((i) => i === focus || [...selSet].some((e) => E[e].s === i || E[e].t === i)));
    else if (focus === null && pair && newPair) frameStars([...pair]);
    lastFocus = focus;
  }

  let lastExt = P().ext;
  setData(lastExt);
  sync();

  return {
    setData: (ext) => {
      if (ext === lastExt) return; // a new set restarts the warm-up, so the layout changes; time/focus never do
      lastExt = ext;
      setData(ext);
    },
    restyle: () => restyle(),
    zoom: (k) => {
      const c = G.camera().position, o = ctl.target;
      G.cameraPosition(aboveDisk({ x: o.x + (c.x - o.x) * k, y: o.y + (c.y - o.y) * k, z: o.z + (c.z - o.z) * k }), o, 400 * ms());
    },
    home: () => {
      if (sector) focusSector(null);
      goHome();
    },
    spin: (on) => {
      setSpin(on ?? !ctl.autoRotate);
      motionOn = Boolean(ctl.autoRotate); // ⏸ also pauses the new motion; ↻ resumes both
      return Boolean(ctl.autoRotate);
    },
    focusSector,
    setGlow: (v) => {
      glowTween?.stop();
      glowNow = v;
      bloom.strength = v;
    },
    setEdges: (v) => {
      edgeA = v;
      lineMat.opacity = Math.min(1, v * 1.3);
      for (const e of selSet) if (!fading.has(e)) linkMat(e).opacity = baseAlpha(); // only the drawn ones
    },
    intro: () => {
      if (!started || P().reducedMotion) return; // before the first warm-up the start-up intro already plays
      if (sector) focusSector(null);
      setSpin(false);
      glowTween?.stop();
      G.cameraPosition({ x: 0, y: 500, z: 2600 }, { x: 0, y: 0, z: 0 });
      glowTween = animate(0, glowNow, { duration: 3, ease: "easeOut", onUpdate: (v) => (bloom.strength = v) });
      later(() => {
        G.cameraPosition(HOME(), { x: 0, y: 0, z: 0 }, 3000);
        later(() => setSpin(true), 3100);
      }, 300);
    },
    snap: () => ({ edges: set.edges, nodesSet: set.nodes, dust, anchor, shown, links: act.links, nodes: act.nodes, deg: act.deg }),
    dispose: () => {
      running = false;
      cancelAnimationFrame(raf);
      for (const id of timers) window.clearTimeout(id);
      io.disconnect();
      ro.disconnect();
      document.removeEventListener("visibilitychange", onVis);
      renderer.domElement.removeEventListener("webglcontextlost", lost);
      renderer.domElement.removeEventListener("pointermove", onMove);
      renderer.domElement.removeEventListener("pointerdown", stopSpin);
      release();
      glowTween?.stop();
      G.pauseAnimation();
      scene.traverse((o) => {
        const m = o as THREE.Mesh;
        m.geometry?.dispose();
        for (const mat of ([] as THREE.Material[]).concat(m.material ?? [])) mat.dispose();
      });
      for (const d of disposables) d.dispose();
      for (const m of linkMats.values()) m.dispose();
      bloom.dispose();
      G._destructor(); // empties the scene, disposes controls, renderer and composer
      renderer.forceContextLoss(); // hand the WebGL context back now, not at garbage collection
      renderer.domElement.remove();
      labelBox.replaceChildren();
    },
  };
}
