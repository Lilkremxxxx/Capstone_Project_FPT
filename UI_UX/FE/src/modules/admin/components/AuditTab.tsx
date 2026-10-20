import { useQuery } from "@tanstack/react-query";

import { adminApi } from "@/modules/admin/api";
import { errorText } from "@/modules/admin/components/UsersTab";
import { EVENT_LABEL } from "@/modules/admin/labels";

function detail(payload: Record<string, unknown>): string {
  const who = typeof payload.email === "string" ? payload.email : "";
  const resource = typeof payload.resource === "string" ? ` · ${payload.resource}` : "";
  const changes = payload.changes && typeof payload.changes === "object" ? ` · ${JSON.stringify(payload.changes)}` : "";
  return `${who}${resource}${changes}`;
}

export function AuditTab() {
  const query = useQuery({ queryKey: ["admin", "audit"], queryFn: () => adminApi.auditLogs(50) });

  return (
    <div className="space-y-3">
      {query.error ? (
        <p role="alert" className="rounded-xl bg-destructive/10 px-3 py-2 text-sm text-destructive">
          {errorText(query.error)}
        </p>
      ) : null}
      {query.data?.length === 0 ? <p className="surface p-6 text-center text-muted-foreground">Chưa có hoạt động nào.</p> : null}
      <ul className="space-y-2">
        {query.data?.map((entry) => (
          <li key={entry.id} className="surface flex flex-col gap-1 p-4 sm:flex-row sm:items-baseline sm:justify-between">
            <div className="min-w-0">
              <p className="font-medium">{EVENT_LABEL[entry.event_type] ?? entry.event_type}</p>
              <p className="break-words font-mono text-xs text-muted-foreground">{detail(entry.payload)}</p>
            </div>
            <time className="shrink-0 text-xs text-muted-foreground" dateTime={entry.created_at}>
              {new Date(entry.created_at).toLocaleString("vi-VN")}
            </time>
          </li>
        ))}
      </ul>
    </div>
  );
}
