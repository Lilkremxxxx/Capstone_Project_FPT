import { useMutation, useQuery } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { Copy, Database, Eye, Network, Play, Table2 } from "lucide-react";
import { lazy, Suspense, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";

import { useAuth } from "@/app/providers/AuthProvider";
import { PageHeader } from "@/components/PageHeader";
import { Button } from "@/components/ui/button";
import { ContextMenu, copyItem } from "@/components/ui/context-menu";
import { itemVariants, listVariants } from "@/design/motion";
import { cn, formatBytes } from "@/lib/utils";
import { errorText } from "@/modules/admin/components/UsersTab";
import { dataApi } from "@/modules/data/api";
import { ResultTable, TableSheet } from "@/modules/data/components/TableSheet";

// The relation graph is its own chunk: the table view never downloads it.
const GraphView = lazy(() => import("@/modules/data/components/GraphView"));

const number = new Intl.NumberFormat("vi-VN");
const KIND = { table: "bảng", view: "view", matview: "materialized view" } as const;

function Console({ database }: { database: string }) {
  const [sql, setSql] = useState("select stock_id, date, close from finstar.ohlcv_daily order by date desc limit 20");
  const run = useMutation({ mutationFn: () => dataApi.console(database, sql) });
  return (
    <section className="surface space-y-3 p-4" aria-label="Console SQL">
      <div className="flex items-center justify-between gap-3">
        <h2 className="text-sm font-semibold">Console SQL <span className="font-mono text-xs text-muted-foreground">· {database} · chỉ SELECT · tối đa 500 dòng · 8 s</span></h2>
        <Button size="sm" onClick={() => run.mutate()} disabled={run.isPending || !sql.trim()}><Play /> Chạy (Ctrl+Enter)</Button>
      </div>
      <textarea
        value={sql}
        onChange={(e) => setSql(e.target.value)}
        onKeyDown={(e) => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); run.mutate(); } }}
        aria-label="Câu lệnh SQL"
        spellCheck={false}
        className="h-28 w-full resize-y rounded-xl border border-foreground/15 bg-black/30 p-3 font-mono text-xs outline-none focus-visible:ring-2 focus-visible:ring-ring"
      />
      {run.error ? <p role="alert" className="rounded-xl bg-destructive/10 px-3 py-2 text-sm text-destructive">{errorText(run.error)}</p> : null}
      {run.data ? (
        <div className="flex max-h-[60dvh] flex-col gap-2">
          <p className="text-xs text-muted-foreground">{number.format(run.data.rows.length)} dòng{run.data.truncated ? " · đã cắt 500 dòng" : ""}</p>
          <ResultTable columns={run.data.columns.map((name) => ({ name }))} rows={run.data.rows} />
        </div>
      ) : null}
    </section>
  );
}

export function DataPage() {
  const { user } = useAuth();
  const [params, setParams] = useSearchParams();
  const [open, setOpen] = useState<{ database: string; schema: string; table: string } | null>(null);

  const graph = params.get("view") === "graph";
  const databases = useQuery({ queryKey: ["data", "databases"], queryFn: dataApi.databases, refetchInterval: 60_000, enabled: !graph });
  const selected = params.get("db") ?? databases.data?.[0]?.name ?? null;
  const tables = useQuery({ queryKey: ["data", "tables", selected], queryFn: () => dataApi.tables(selected!), enabled: Boolean(selected) && !graph, retry: false });
  const bySchema = useMemo(() => {
    const groups = new Map<string, NonNullable<typeof tables.data>>();
    for (const t of tables.data ?? []) groups.set(t.schema, [...(groups.get(t.schema) ?? []), t]);
    return [...groups.entries()];
  }, [tables.data]);

  return (
    <div className="space-y-5 p-4 md:p-6">
      <PageHeader
        eyebrow="Dữ liệu"
        title="DB explorer"
        description={graph ? "Đồ thị quan hệ giữa 48 mã: sở hữu, tín dụng, hợp tác… theo từng ngày (tin tức, BCTN, BCTC)" : "Chỉ đọc · fin_cap (dữ liệu thị trường) và finstar_app (ứng dụng)"}
      />

      <div className="flex flex-wrap gap-2" role="group" aria-label="Chế độ xem">
        {([["tables", "Bảng dữ liệu", Table2], ["graph", "Đồ thị quan hệ", Network]] as const).map(([v, label, Icon]) => (
          <button
            key={v}
            type="button"
            aria-pressed={graph === (v === "graph")}
            onClick={() => setParams(v === "graph" ? { view: "graph" } : params.get("db") ? { db: params.get("db")! } : {}, { replace: true })}
            className={cn("inline-flex h-11 items-center gap-2 rounded-full border px-4 text-sm font-medium transition-colors", graph === (v === "graph") ? "border-foreground/40 bg-foreground/15" : "border-foreground/15 hover:bg-foreground/10")}
          >
            <Icon className="size-4" aria-hidden />
            {label}
          </button>
        ))}
      </div>

      {graph ? (
        <Suspense fallback={<div className="surface h-[60dvh] animate-pulse" role="status" aria-label="Đang tải đồ thị" />}>
          <GraphView />
        </Suspense>
      ) : (
      <>

      <div className="flex flex-wrap gap-2" role="group" aria-label="Database">
        {databases.data?.map((d) => (
          <button
            key={d.name}
            type="button"
            aria-pressed={selected === d.name}
            onClick={() => setParams({ db: d.name }, { replace: true })}
            className={cn("inline-flex h-11 items-center gap-2 rounded-full border px-4 text-sm transition-colors", selected === d.name ? "border-foreground/40 bg-foreground/15" : "border-foreground/15 hover:bg-foreground/10")}
          >
            <Database className="size-4" aria-hidden />
            <span className="font-mono">{d.name}</span>
            <span className="text-xs text-muted-foreground">{formatBytes(d.size)}</span>
          </button>
        ))}
      </div>

      {databases.error ? <p role="alert" className="rounded-xl bg-destructive/10 px-3 py-2 text-sm text-destructive">{errorText(databases.error)}</p> : null}
      {tables.error ? <p role="alert" className="rounded-xl bg-destructive/10 px-3 py-2 text-sm text-destructive">{errorText(tables.error)}</p> : null}
      {tables.isLoading ? <div className="surface h-32 animate-pulse" aria-hidden /> : null}

      {user?.is_superuser && selected ? <Console database={selected} /> : null}

      <motion.div variants={listVariants} initial="initial" animate="animate" key={selected} className="space-y-5">
        {bySchema.map(([schema, items]) => (
          <section key={schema} aria-label={`Schema ${schema}`} className="space-y-2">
            <h2 className="font-mono text-sm font-semibold">{schema} <span className="font-sans font-normal text-muted-foreground">· {items.length}</span></h2>
            <ul className="grid gap-2 md:grid-cols-2 xl:grid-cols-3">
              {items.map((t) => (
                <ContextMenu key={t.name} items={[{ label: "Xem dữ liệu", icon: Table2, onSelect: () => setOpen({ database: selected!, schema, table: t.name }) }, copyItem("Sao chép tên", `${schema}.${t.name}`, Copy)]}>
                  <motion.li variants={itemVariants}>
                    <button type="button" onClick={() => setOpen({ database: selected!, schema, table: t.name })} className="flex w-full items-center gap-3 rounded-xl border border-foreground/10 bg-foreground/[0.04] p-3 text-left transition-colors hover:bg-foreground/[0.08]">
                      {t.kind === "table" ? <Table2 className="size-5 shrink-0" aria-hidden /> : <Eye className="size-5 shrink-0" aria-hidden />}
                      <span className="min-w-0 flex-1">
                        <span className="block truncate font-mono text-sm">{t.name}</span>
                        <span className="block text-xs text-muted-foreground">{KIND[t.kind]}</span>
                      </span>
                      <span className="shrink-0 text-right text-xs text-muted-foreground">
                        {t.estimated_rows != null ? <span className="block">~{number.format(t.estimated_rows)} dòng</span> : null}
                        {t.size != null ? <span className="block">{formatBytes(t.size)}</span> : null}
                      </span>
                    </button>
                  </motion.li>
                </ContextMenu>
              ))}
            </ul>
          </section>
        ))}
      </motion.div>

      <TableSheet target={open} onClose={() => setOpen(null)} />
      </>
      )}
    </div>
  );
}
