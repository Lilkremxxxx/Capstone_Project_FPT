// Point-in-time rules of the relation graph. Port of Nam's KG/build_graph.py: active() (latest evidence <= t decides;
// `ended` or older than 24 months = off) and edges48() (ticker pairs + own/co "bridges" through a shared unlisted holder
// of 2..6 tickers), plus the 2-hop path rule of merged/code/pair_paths.py. BE/scripts/export_kg.py turns active() into
// closed-open date intervals per edge (proved equal on every date where it can change), so here a check is a <= t < b.

export type RelType = "own" | "co" | "credit" | "trade" | "coop" | "deal" | "compete" | "legal" | "input" | "other";
export type Confidence = "nam" | "bctc" | "live";

export type KgNode = { id: string; label: string; sector: string | null; t48?: boolean; p: [number, number] };
export type KgEdge = {
  id: string;
  s: number;
  t: number;
  type: RelType;
  conf: Confidence;
  src: string[];
  n: number;
  on: [string, string][];
  nd?: [string, string][]; // [date, mechanism] of the news / annual-report rows: the 3D evidence stars
};
export type KgMeta = {
  frozen: string;
  updated: string;
  frozen_sha256: string;
  events: number;
  events_live: number;
  edges: number;
  nodes: number;
  range: [string, string];
  months: number;
  built_at: string;
  credit: string;
};
export type KgGraph = { meta: KgMeta; sectors: Record<string, string>; nodes: KgNode[]; edges: KgEdge[] };

export type EvidenceRef =
  | { kind: "news"; article: string; url: string | null; title: string | null; site: string | null }
  | { kind: "bctn"; report: string; page: number | null }
  | { kind: "bctc"; file: string; page: number | null; period: string; period_to?: string; file_to?: string; page_to?: number | null };
export type Evidence = { d: string; to?: string; n?: number; st: string; s: string; src: string; mech: string; live?: boolean; ref: EvidenceRef };

// Colours: Nam's prototype (FinSTAR_KG_viz/common.js). Labels: the type list of Nam's prompt_edge.md.
export const TYPES: Record<RelType, { label: string; color: string }> = {
  own: { label: "Sở hữu", color: "#f72585" },
  co: { label: "Chung chủ / lãnh đạo", color: "#b388ff" },
  credit: { label: "Tín dụng", color: "#4cc9f0" },
  trade: { label: "Mua bán", color: "#fb8500" },
  coop: { label: "Hợp tác", color: "#80ed99" },
  deal: { label: "Thương vụ", color: "#ffd6a5" },
  compete: { label: "Cạnh tranh", color: "#ef476f" },
  legal: { label: "Pháp lý", color: "#e9ff70" },
  input: { label: "Đầu vào", color: "#ffb703" },
  other: { label: "Khác", color: "#8d99ae" },
};
export const TYPE_ORDER = Object.keys(TYPES) as RelType[];

export const SECTOR_COLOR: Record<string, string> = {
  banking: "#4cc9f0",
  securities: "#48bfe3",
  real_estate: "#f72585",
  materials_steel: "#adb5bd",
  chemicals_fertilizers: "#80ed99",
  energy_oil_gas: "#ffb703",
  technology_retail: "#7b2ff7",
  consumer_goods: "#ff99c8",
  logistics_transport: "#06d6a0",
  insurance: "#64dfdf",
};

// Stock_universe.json's "survivorship_distressed" is a sampling bucket, not a sector: its 6 tickers go to their real sector.
export const SECTOR_FIX: Record<string, string> = { NVL: "real_estate", CII: "real_estate", ITA: "real_estate", SBT: "consumer_goods", HAG: "consumer_goods", BVH: "insurance" };

/** Applied once to GET /data/kg/graph (dataApi.kgGraph), so 2D, 3D, chips and overview bars all see real sectors. */
export function fixSectors(g: KgGraph): KgGraph {
  const sectors = Object.fromEntries(Object.entries(g.sectors).filter(([k]) => k !== "survivorship_distressed"));
  return {
    ...g,
    sectors: { ...sectors, insurance: "Bảo hiểm" },
    nodes: g.nodes.map((n) => (n.t48 && SECTOR_FIX[n.id] ? { ...n, sector: SECTOR_FIX[n.id] } : n)),
  };
}
export const EXTERNAL_COLOR = "#8a93a3";

export const SOURCE_LABEL: Record<string, string> = { news: "Tin tức", bctn: "BCTN", bctc_notes: "BCTC thuyết minh", bctc_rpt: "BCTC bên liên quan" };
export const CONF_LABEL: Record<Confidence, string> = { nam: "Đã chấm", bctc: "Chưa kiểm", live: "Mới, chưa kiểm" };

export const isOn = (e: Pick<KgEdge, "on">, t: string) => e.on.some(([a, b]) => a <= t && t < b);
/** Start of the interval that holds t: "hiệu lực từ". */
export const sinceAt = (e: Pick<KgEdge, "on">, t: string) => e.on.find(([a, b]) => a <= t && t < b)?.[0];

type Node48 = Pick<KgNode, "t48">;
type EdgeLite = Pick<KgEdge, "s" | "t" | "type" | "on">;

const key = (a: number, b: number) => (a < b ? `${a}-${b}` : `${b}-${a}`);

/** Nam's edges48(): ticker pairs at t, keys "i-j" (node indices, i < j). */
export function pairs48(nodes: Node48[], active: EdgeLite[], bridge = true): Set<string> {
  const out = new Set<string>();
  const holders = new Map<number, Set<number>>();
  for (const e of active) {
    const a48 = Boolean(nodes[e.s].t48), b48 = Boolean(nodes[e.t].t48);
    if (a48 && b48) out.add(key(e.s, e.t));
    else if (bridge && a48 !== b48 && (e.type === "own" || e.type === "co")) {
      const [t48, ext] = a48 ? [e.s, e.t] : [e.t, e.s];
      holders.set(ext, (holders.get(ext) ?? new Set()).add(t48));
    }
  }
  for (const s of holders.values()) {
    if (s.size < 2 || s.size > 6) continue;
    const v = [...s];
    for (let i = 0; i < v.length; i++) for (let j = i + 1; j < v.length; j++) out.add(key(v[i], v[j]));
  }
  return out;
}

export type Hop<E> = { x: number; a: E; b: E };

/** pair_paths rule: direct ticker pairs, and A–X–B paths through an unlisted X with both hops on at t (no `input` hop).
 *  `via` maps a pair key to its paths; `hubDegree` = tickers an X touches (> 6 = hub, Nam's bridge limit). */
export function links48<E extends EdgeLite>(nodes: Node48[], active: E[]) {
  const direct = new Map<string, E[]>();
  const hops = new Map<number, { t48: number; e: E }[]>();
  for (const e of active) {
    const a48 = Boolean(nodes[e.s].t48), b48 = Boolean(nodes[e.t].t48);
    if (a48 && b48) {
      const k = key(e.s, e.t);
      direct.set(k, [...(direct.get(k) ?? []), e]);
    } else if (a48 !== b48 && e.type !== "input") {
      const [t48, ext] = a48 ? [e.s, e.t] : [e.t, e.s];
      hops.set(ext, [...(hops.get(ext) ?? []), { t48, e }]);
    }
  }
  const via = new Map<string, Hop<E>[]>();
  const hubDegree = new Map<number, number>();
  for (const [x, hs] of hops) {
    hubDegree.set(x, new Set(hs.map((h) => h.t48)).size);
    for (let i = 0; i < hs.length; i++)
      for (let j = i + 1; j < hs.length; j++) {
        if (hs[i].t48 === hs[j].t48) continue;
        const [p, q] = hs[i].t48 < hs[j].t48 ? [hs[i], hs[j]] : [hs[j], hs[i]];
        const k = key(p.t48, q.t48);
        via.set(k, [...(via.get(k) ?? []), { x, a: p.e, b: q.e }]);
      }
  }
  return { direct, via, hubDegree };
}

/** Slider stops: every month end from the first evidence to `last`, then `last` itself (as Nam's prototype). */
export function monthSteps(first: string, last: string): string[] {
  const out: string[] = [];
  let y = +first.slice(0, 4), m = +first.slice(5, 7);
  while (`${y}-${String(m).padStart(2, "0")}` <= last.slice(0, 7)) {
    const end = new Date(Date.UTC(y, m, 0)).toISOString().slice(0, 10);
    out.push(end < last ? end : last);
    if (++m > 12) { m = 1; y++; }
  }
  return out;
}

export const viDate = (d: string) => `${d.slice(8, 10)}/${d.slice(5, 7)}/${d.slice(0, 4)}`;
