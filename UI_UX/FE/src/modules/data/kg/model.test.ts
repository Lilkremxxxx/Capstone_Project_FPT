import { describe, expect, it } from "vitest";

import fixture from "@/modules/data/kg/kg_parity.fixture.json";
import { isOn, links48, monthSteps, pairs48, type RelType } from "@/modules/data/kg/model";

// Fixture written by BE/scripts/export_kg.py --fixture: the frozen graphs as intervals (externals anonymous) and the pair
// sets Python computed with Nam's build_graph.edges48() / merged/code/pair_paths.py on the raw evidence rows.
type Side = {
  nodes: string[];
  edges: [number, number, RelType, [string, string][]][];
  expected: Record<string, { bridge: string[]; no_bridge: string[] }>;
  paths: Record<string, { pairs: string[]; n_paths: number }>;
};
const sides = fixture as unknown as Record<"merged" | "nam", Side>;

function load(side: Side) {
  const nodes = side.nodes.map((id) => ({ id, t48: id !== "" }));
  const edges = side.edges.map(([s, t, type, on]) => ({ s, t, type, on }));
  const name = (k: string) => k.split("-").map((i) => nodes[+i].id).sort().join("-");
  return { nodes, edges, name };
}

// graph_report.json (Nam) and graph_report_merged.json: ticker pairs at 30/06, with bridges / without
const REPORT = {
  nam: { "2021-06-30": [43, 43], "2022-06-30": [88, 88], "2023-06-30": [101, 101], "2024-06-30": [94, 93], "2025-06-30": [106, 104] },
  merged: { "2021-06-30": [43, 43], "2022-06-30": [88, 88], "2023-06-30": [101, 101], "2024-06-30": [96, 95], "2025-06-30": [108, 106] },
} as const;

describe.each(["nam", "merged"] as const)("parity with Python, %s graph", (which) => {
  const { nodes, edges, name } = load(sides[which]);

  it.each(Object.entries(REPORT[which]))("ticker pairs on %s", (t, [bridged, plain]) => {
    const active = edges.filter((e) => isOn(e, t));
    const withBridge = [...pairs48(nodes, active)].map(name).sort();
    const without = [...pairs48(nodes, active, false)].map(name).sort();
    expect([withBridge.length, without.length]).toEqual([bridged, plain]);
    expect(withBridge).toEqual(sides[which].expected[t].bridge); // same pairs, not only the same count
    expect(without).toEqual(sides[which].expected[t].no_bridge);
  });
});

describe("2-hop paths (merged/pair_paths_<t>.parquet)", () => {
  const { nodes, edges, name } = load(sides.merged);
  it.each([
    ["2026-12-02", 117, 93],
    ["2023-06-30", 101, 74],
  ])("%s: %i pairs, %i paths", (t, pairs, paths) => {
    const { direct, via } = links48(nodes, edges.filter((e) => isOn(e, t)));
    const all = [...new Set([...direct.keys(), ...via.keys()])].map(name).sort();
    expect(all).toEqual(sides.merged.paths[t].pairs);
    expect(all.length).toBe(pairs);
    expect([...via.values()].reduce((n, v) => n + v.length, 0)).toBe(paths);
    if (t === "2026-12-02") expect(direct.has([...via.keys()].find((k) => name(k) === "MBB-VNM")!)).toBe(false); // only via SCIC
  });
});

describe("intervals and slider", () => {
  it("is closed-open", () => {
    const e = { on: [["2022-02-28", "2024-03-01"]] as [string, string][] };
    expect([isOn(e, "2022-02-27"), isOn(e, "2022-02-28"), isOn(e, "2024-02-29"), isOn(e, "2024-03-01")]).toEqual([false, true, true, false]);
  });
  it("steps through month ends and ends on the last day", () => {
    const s = monthSteps("2024-01-15", "2024-03-10");
    expect(s).toEqual(["2024-01-31", "2024-02-29", "2024-03-10"]);
  });
});
