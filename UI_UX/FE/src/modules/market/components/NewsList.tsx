import { safeUrl } from "@/lib/utils";
import type { NewsItem } from "@/modules/market/api";

export function NewsList({ items, showTicker = true }: { items: NewsItem[]; showTicker?: boolean }) {
  if (!items.length) return <p className="text-sm text-muted-foreground">Chưa có tin.</p>;
  return (
    <ul className="divide-y divide-foreground/10">
      {items.map((n, i) => (
        <li key={i} className="flex gap-3 py-2">
          {showTicker ? <span className="mt-0.5 rounded bg-foreground/10 px-1.5 py-0.5 font-mono text-[11px]">{n.ticker}</span> : null}
          <div className="min-w-0">
            {safeUrl(n.url) ? (
              <a href={safeUrl(n.url)!} target="_blank" rel="noreferrer" className="line-clamp-2 text-sm hover:underline">{n.title}</a>
            ) : (
              <span className="line-clamp-2 text-sm">{n.title}</span>
            )}
            {n.summary ? <p className="line-clamp-2 text-xs text-muted-foreground">{n.summary}</p> : null}
            <p className="text-[11px] text-muted-foreground">{n.source ?? ""} · {n.catalyst ?? "—"} · {(n.time ?? "").slice(0, 10)}</p>
          </div>
        </li>
      ))}
    </ul>
  );
}
