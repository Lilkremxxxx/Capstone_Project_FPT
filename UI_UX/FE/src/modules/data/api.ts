import { type Evidence, fixSectors, type KgGraph } from "@/modules/data/kg/model";
import { apiRequest } from "@/shared/api/http";

export type DatabaseInfo = { name: string; size: number; connectable: boolean };
export type TableInfo = { schema: string; name: string; kind: "table" | "view" | "matview"; estimated_rows: number | null; size: number | null };
export type TableRows = {
  database: string;
  schema: string;
  table: string;
  columns: { name: string; type: string; masked: boolean }[];
  rows: (string | null)[][];
  limit: number;
  offset: number;
  estimated_total: number | null;
};
export type ConsoleResult = { database: string; columns: string[]; rows: (string | null)[][]; truncated: boolean };

export const dataApi = {
  databases: () => apiRequest<DatabaseInfo[]>("/data/databases"),
  tables: (database: string) => apiRequest<TableInfo[]>(`/data/databases/${encodeURIComponent(database)}/tables`),
  rows: (database: string, schema: string, table: string, limit: number, offset: number) =>
    apiRequest<TableRows>(`/data/databases/${[database, "tables", schema, table].map(encodeURIComponent).join("/")}?limit=${limit}&offset=${offset}`),
  kgGraph: () => apiRequest<KgGraph>("/data/kg/graph").then(fixSectors),
  kgEvidence: (edgeId: string) => apiRequest<Evidence[]>(`/data/kg/edges/${encodeURIComponent(edgeId)}/evidence`),
  console: (database: string, sql: string) => apiRequest<ConsoleResult>("/data/console", { method: "POST", body: JSON.stringify({ database, sql }) }),
};
