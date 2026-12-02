// Guided tour of the 3D view (demo mode): a few relations picked from the graded graph, each with the date it is shown
// at. `from` = the tour first shows that date, then moves to `t`, so the relation is seen appearing (or ending).
// Texts only restate the evidence rows of kg_evidence.json for that edge; the details panel lists the rows themselves.
import type { KgGraph, RelType } from "@/modules/data/kg/model";

export type TourStop = { a: string; b: string; type: RelType; from?: string; t?: string; title: string; text: string };
export type TourPlan = TourStop & { i: number; j: number; edge: number };

export const TOUR: TourStop[] = [
  {
    a: "VIC",
    b: "VHM",
    type: "own",
    title: "Vingroup – Vinhomes",
    text: "Vingroup là công ty mẹ của Vinhomes. Quan hệ sở hữu này được nhắc liên tục từ 2020 trong tin tức, báo cáo thường niên và BCTC.",
  },
  {
    a: "MSN",
    b: "TCB",
    type: "own",
    title: "Masan – Techcombank",
    text: "Masan nắm 30,6% lợi ích kinh tế tại Techcombank: một sợi dây nối hàng tiêu dùng với ngân hàng mà bảng giá không cho thấy.",
  },
  {
    a: "VPB",
    b: "NVL",
    type: "credit",
    from: "2023-03-01",
    t: "2023-07-01",
    title: "VPBank – Novaland: quan hệ xuất hiện",
    text: "Tháng 4/2023, tin tức ghi VPBank nắm trái phiếu và có dư nợ Novaland. Cạnh tín dụng sáng lên trên đồ thị đúng từ thời điểm đó.",
  },
  {
    a: "BID",
    b: "HAG",
    type: "credit",
    from: "2025-09-01",
    t: "2026-01-01",
    title: "BIDV – HAGL: quan hệ kết thúc",
    text: "BIDV từng là trái chủ lớn nhất của HAGL. Cuối 2025, tin tức ghi BIDV đã bán toàn bộ trái phiếu HAGL cho DATC, nên cạnh tín dụng tắt: đồ thị chỉ dùng điều đã biết tới ngày đang xem.",
  },
];

/** Stops whose two tickers and relation exist in this graph (a rebuilt graph may lack one: that stop is skipped). */
export function resolveTour(graph: Pick<KgGraph, "nodes" | "edges">, stops: TourStop[] = TOUR): TourPlan[] {
  const byId = new Map(graph.nodes.map((n, k) => [n.id, k]));
  return stops.flatMap((s) => {
    const i = byId.get(s.a), j = byId.get(s.b);
    if (i === undefined || j === undefined) return [];
    const hits = graph.edges.flatMap((e, k) => (e.type === s.type && ((e.s === i && e.t === j) || (e.s === j && e.t === i)) ? [k] : []));
    const edge = hits.find((k) => graph.edges[k].conf === "nam") ?? hits[0]; // the graded edge when BCTC has its own
    return edge === undefined ? [] : [{ ...s, i, j, edge }];
  });
}
