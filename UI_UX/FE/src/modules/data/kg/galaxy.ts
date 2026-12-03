// Data for the 3D "universe" view (port of Nam's kg_galaxy.html), built from kg_graph.json, not from Nam's data.js.
import { isOn, type KgEdge, type KgGraph, type RelType } from "@/modules/data/kg/model";

const BCTC = new Set(["bctc_notes", "bctc_rpt"]);
export const hasBctc = (e: Pick<KgEdge, "src">) => e.src.some((s) => BCTC.has(s));
/** Has a news / annual-report (or weekly live) row: the evidence Nam's prototype drew. */
export const graded = (e: Pick<KgEdge, "src">) => e.src.some((s) => !BCTC.has(s));

/** Nodes and edges fed to the 3D engine. Default = every ticker + edges with a news/BCTN source (this is Nam's graph:
 *  247 nodes, 482 edges); `ext` adds the edges, and so the companies, known only from BCTC notes. */
export function galaxySet(graph: Pick<KgGraph, "nodes" | "edges">, ext: boolean) {
  const edges: number[] = [];
  graph.edges.forEach((e, i) => (ext || graded(e) ? edges.push(i) : 0));
  const nodes = new Set<number>();
  graph.nodes.forEach((n, i) => (n.t48 ? nodes.add(i) : 0));
  for (const i of edges) {
    nodes.add(graph.edges[i].s);
    nodes.add(graph.edges[i].t);
  }
  return { nodes: [...nodes], edges };
}

export type Dust = { edge: number; d: string; mech?: string };

/** Evidence stars, oldest first: one per news / annual-report row (as Nam). With `ext` (BCTC toggle) BCTC quarters add
 *  one star per validity interval of the edge, so a subsidiary listed in 24 quarterly reports is one star, not 24. */
export function dustOf(graph: Pick<KgGraph, "edges">, edges: number[], ext: boolean): Dust[] {
  const out: Dust[] = [];
  for (const i of edges) {
    const e = graph.edges[i];
    for (const [d, mech] of e.nd ?? []) out.push({ edge: i, d, mech });
    if (ext && hasBctc(e)) for (const [d] of e.on) out.push({ edge: i, d });
  }
  return out.sort((p, q) => (p.d < q.d ? -1 : p.d > q.d ? 1 : 0));
}

/** Number of stars visible at day t (the list is sorted, so this is the draw range). */
export function dustUntil(dust: Dust[], t: string) {
  let lo = 0, hi = dust.length;
  while (lo < hi) {
    const m = (lo + hi) >> 1;
    if (dust[m].d <= t) lo = m + 1;
    else hi = m;
  }
  return lo;
}

/** Edges on at t (type filter applied), the nodes they touch (+ every ticker) and each node's number of edges. */
export function activeAt(graph: Pick<KgGraph, "nodes" | "edges">, edges: number[], t: string, types: Set<RelType>) {
  const links = edges.filter((i) => types.has(graph.edges[i].type) && isOn(graph.edges[i], t));
  const nodes = new Set<number>();
  graph.nodes.forEach((n, i) => (n.t48 ? nodes.add(i) : 0));
  const deg = new Map<number, number>();
  for (const i of links)
    for (const k of [graph.edges[i].s, graph.edges[i].t]) {
      nodes.add(k);
      deg.set(k, (deg.get(k) ?? 0) + 1);
    }
  return { links, nodes, deg };
}

/** First evidence day of an edge (news/BCTN row or start of its first BCTC interval). */
export const firstDay = (e: Pick<KgEdge, "nd" | "on">) => [e.nd?.[0]?.[0], e.on[0]?.[0]].filter(Boolean).sort()[0] ?? "";

/** Per month stop: active relations, entities with an active relation, stars dated that month (Nam's STEP_STATS). */
export function stepStats(graph: Pick<KgGraph, "nodes" | "edges">, edges: number[], dust: Dust[], steps: string[]) {
  const perMonth = new Map<string, number>();
  for (const d of dust) perMonth.set(d.d.slice(0, 7), (perMonth.get(d.d.slice(0, 7)) ?? 0) + 1);
  return steps.map((t) => {
    const ents = new Set<number>();
    let rel = 0;
    for (const i of edges) {
      if (!isOn(graph.edges[i], t)) continue;
      rel++;
      ents.add(graph.edges[i].s).add(graph.edges[i].t);
    }
    return { t, rel, ents: ents.size, ev: perMonth.get(t.slice(0, 7)) ?? 0 };
  });
}

export type Selection = { focus: number | null; pair: [number, number] | null; sector: string | null };

/** Relations the 3D view draws (all others stay hidden, so the default sky is just the 48 stars):
 *  nothing selected -> none; a star -> its active relations; a relation (edge, evidence star, tour stop) -> the active
 *  relations between its two ends; a sector -> active relations of its tickers that stay inside the sector or reach an
 *  outside (unlisted) entity. `active` = edges on at the viewed day after the type filter. */
export function selectedEdges(graph: Pick<KgGraph, "nodes" | "edges">, active: number[], sel: Selection): number[] {
  const E = graph.edges, N = graph.nodes;
  if (sel.focus !== null) return active.filter((i) => E[i].s === sel.focus || E[i].t === sel.focus);
  if (sel.pair) {
    const [a, b] = sel.pair;
    return active.filter((i) => (E[i].s === a && E[i].t === b) || (E[i].s === b && E[i].t === a));
  }
  if (sel.sector) {
    const inside = (k: number) => N[k].t48 && N[k].sector === sel.sector;
    return active.filter((i) => {
      const { s, t } = E[i];
      return (inside(s) && (inside(t) || !N[t].t48)) || (inside(t) && !N[s].t48);
    });
  }
  return [];
}
