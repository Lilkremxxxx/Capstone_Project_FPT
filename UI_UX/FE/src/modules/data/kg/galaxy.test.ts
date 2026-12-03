import { describe, expect, it } from "vitest";

import { activeAt, dustOf, dustUntil, firstDay, galaxySet, selectedEdges, stepStats } from "@/modules/data/kg/galaxy";
import { fixSectors, type KgGraph } from "@/modules/data/kg/model";
import type { KgEdge, KgNode, RelType } from "@/modules/data/kg/model";

const node = (id: string, t48 = false): KgNode => ({ id, label: id, sector: t48 ? "banking" : null, p: [0, 0], ...(t48 ? { t48: true } : {}) });
const edge = (s: number, t: number, src: string[], on: [string, string][], nd: string[] = []): KgEdge =>
  ({ id: `${s}${t}${src[0]}`, s, t, type: "own", conf: "nam", src, n: nd.length, on, nd: nd.map((d) => [d, "cơ chế"]) });

// 0 VIC, 1 VHM (tickers) · 2 Vinpearl (news) · 3 a subsidiary only BCTC lists · 4 an entity on an edge with both sources
const nodes = [node("VIC", true), node("VHM", true), node("vinpearl"), node("bctc only"), node("both")];
const edges = [
  edge(0, 1, ["news", "bctn"], [["2021-01-01", "2023-01-01"]], ["2021-01-01", "2022-05-05"]),
  edge(0, 2, ["news"], [["2022-01-01", "2024-01-01"]], ["2022-01-01"]),
  edge(0, 3, ["bctc_notes"], [["2020-05-01", "2022-05-01"], ["2023-01-01", "2026-01-01"]]),
  edge(1, 4, ["bctc_notes", "news"], [["2024-01-01", "2026-01-01"]], ["2024-03-03"]),
];
const graph = { nodes, edges };

describe("3D data adapter", () => {
  it("default set = tickers + entities with a news/BCTN edge; ext adds BCTC-only ones", () => {
    expect(galaxySet(graph, false)).toEqual({ nodes: [0, 1, 2, 4], edges: [0, 1, 3] });
    expect(galaxySet(graph, true)).toEqual({ nodes: [0, 1, 2, 3, 4], edges: [0, 1, 2, 3] });
  });

  it("one star per news/BCTN row, one per BCTC interval, sorted by date", () => {
    const def = dustOf(graph, galaxySet(graph, false).edges, false); // Nam's evidence only: news / annual-report rows
    expect(def.map((x) => x.d)).toEqual(["2021-01-01", "2022-01-01", "2022-05-05", "2024-03-03"]);
    const all = dustOf(graph, galaxySet(graph, true).edges, true);
    expect(all).toHaveLength(def.length + 3); // + one star per BCTC interval (2 + 1), not one per quarter
    expect(dustUntil(all, "2021-12-31")).toBe(2);
    expect(dustUntil(all, "2019-01-01")).toBe(0);
    expect(dustUntil(all, "2030-01-01")).toBe(all.length);
  });

  it("active set, first day and monthly stats", () => {
    const set = galaxySet(graph, false);
    const a = activeAt(graph, set.edges, "2022-06-01", new Set<RelType>(["own"]));
    expect(a.links).toEqual([0, 1]); // edge 3 starts in 2024
    expect(a.deg.get(0)).toBe(2);
    expect(firstDay(edges[2])).toBe("2020-05-01");
    const s = stepStats(graph, set.edges, dustOf(graph, set.edges, false), ["2022-01-31", "2024-03-31"]);
    expect(s).toEqual([{ t: "2022-01-31", rel: 2, ents: 3, ev: 1 }, { t: "2024-03-31", rel: 1, ents: 2, ev: 1 }]);
  });

  it("the survivorship sampling bucket is never shown as a sector", () => {
    const raw = {
      meta: {} as KgGraph["meta"],
      sectors: { real_estate: "Bất động sản & Xây dựng", consumer_goods: "Hàng tiêu dùng & Thực phẩm", survivorship_distressed: "Nhóm xử lý Survivorship Bias" },
      nodes: ["NVL", "CII", "ITA", "SBT", "HAG", "BVH", "VIC"].map((id) => ({ ...node(id, true), sector: id === "VIC" ? "real_estate" : "survivorship_distressed" })),
      edges: [],
    };
    const g = fixSectors(raw);
    expect(Object.keys(g.sectors).sort()).toEqual(["consumer_goods", "insurance", "real_estate"]);
    expect(g.nodes.map((n) => n.sector)).toEqual(["real_estate", "real_estate", "real_estate", "consumer_goods", "consumer_goods", "insurance", "real_estate"]);
  });

  it("draws no relation by default, only the selection's", () => {
    const all = [0, 1, 2, 3];
    expect(selectedEdges(graph, all, { focus: null, pair: null, sector: null })).toEqual([]);
    expect(selectedEdges(graph, all, { focus: 0, pair: null, sector: null })).toEqual([0, 1, 2]); // VIC's three
    expect(selectedEdges(graph, all, { focus: null, pair: [1, 0], sector: null })).toEqual([0]); // VIC-VHM only
    // banking holds VIC and VHM in this fixture: inside pairs and reaches to unlisted entities
    expect(selectedEdges(graph, all, { focus: null, pair: null, sector: "banking" })).toEqual([0, 1, 2, 3]);
    expect(selectedEdges(graph, [1], { focus: 1, pair: null, sector: null })).toEqual([]); // VHM has no active one here
  });
});
