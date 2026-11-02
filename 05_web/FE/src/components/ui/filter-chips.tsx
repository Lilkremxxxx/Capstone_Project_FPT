import { cn } from "@/lib/utils";

export type FilterOption<T extends string> = { value: T; label: string; count?: number };

/** A row of toggle pills (one active at a time), with an optional count per pill. */
export function FilterChips<T extends string>({
  label,
  options,
  value,
  onChange,
}: {
  label: string;
  options: FilterOption<T>[];
  value: T;
  onChange: (value: T) => void;
}) {
  return (
    <div className="flex flex-wrap gap-2" role="group" aria-label={label}>
      {options.map((o) => (
        <button
          key={o.value}
          type="button"
          aria-pressed={value === o.value}
          onClick={() => onChange(o.value)}
          className={cn(
            "h-11 rounded-full border px-4 text-sm font-medium transition-colors",
            value === o.value ? "border-foreground/40 bg-foreground/15" : "border-foreground/15 hover:bg-foreground/10",
          )}
        >
          {o.label}
          {o.count !== undefined ? <span className="ml-1.5 text-muted-foreground">{o.count}</span> : null}
        </button>
      ))}
    </div>
  );
}

/** Pills for "all" plus each status that occurs, counted; statuses keep the order of `labels`, unknown ones go last. */
export function statusOptions<T>(items: T[], statusOf: (item: T) => string, labels: Record<string, string>): FilterOption<string>[] {
  const counts = new Map<string, number>();
  for (const item of items) counts.set(statusOf(item), (counts.get(statusOf(item)) ?? 0) + 1);
  const known = Object.keys(labels).filter((s) => counts.has(s));
  const other = [...counts.keys()].filter((s) => !(s in labels));
  return [
    { value: "all", label: "Tất cả", count: items.length },
    ...[...known, ...other].map((s) => ({ value: s, label: labels[s] ?? s, count: counts.get(s) })),
  ];
}
