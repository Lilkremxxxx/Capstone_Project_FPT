import { CalendarDays, ChevronLeft, ChevronRight, X } from "lucide-react";
import { useState } from "react";

import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";
import { cn } from "@/lib/utils";

const WEEKDAYS = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"];

export const toIso = (d: Date) =>
  `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;

const fromIso = (iso: string) => {
  const [y, m, d] = iso.split("-").map(Number);
  return new Date(y, m - 1, d);
};

/** The weeks of a month as rows of 7 cells (Monday first); days outside the month are null. */
export function buildMonth(year: number, month: number): (Date | null)[][] {
  const first = new Date(year, month, 1);
  const lead = (first.getDay() + 6) % 7; // Monday = 0
  const days = new Date(year, month + 1, 0).getDate();
  const cells: (Date | null)[] = [
    ...Array<null>(lead).fill(null),
    ...Array.from({ length: days }, (_, i) => new Date(year, month, i + 1)),
  ];
  while (cells.length % 7) cells.push(null);
  return Array.from({ length: cells.length / 7 }, (_, w) => cells.slice(w * 7, w * 7 + 7));
}

type Props = {
  value: string; // YYYY-MM-DD or ""
  onChange: (iso: string) => void;
  min?: string; // earliest selectable day, YYYY-MM-DD
  id?: string;
  placeholder?: string;
  "aria-label"?: string;
};

/** A glass calendar popover in place of `<input type="date">`, whose native popup cannot be styled. */
export function DatePicker({ value, onChange, min, id, placeholder = "Chọn ngày", "aria-label": ariaLabel }: Props) {
  const [open, setOpen] = useState(false);
  const start = value ? fromIso(value) : new Date();
  const [cursor, setCursor] = useState({ year: start.getFullYear(), month: start.getMonth() });
  const weeks = buildMonth(cursor.year, cursor.month);
  const shift = (delta: number) => {
    const d = new Date(cursor.year, cursor.month + delta, 1);
    setCursor({ year: d.getFullYear(), month: d.getMonth() });
  };
  const today = toIso(new Date());

  return (
    <Popover open={open} onOpenChange={setOpen}>
      <PopoverTrigger asChild>
        <button
          type="button"
          id={id}
          aria-label={ariaLabel}
          className="flex h-11 w-full items-center justify-between gap-2 rounded-xl border border-input bg-foreground/[0.06] px-3 text-left text-sm outline-none transition-colors hover:bg-foreground/10 focus-visible:ring-2 focus-visible:ring-ring"
        >
          <span className={cn("truncate", !value && "text-muted-foreground")}>
            {value ? fromIso(value).toLocaleDateString("vi-VN") : placeholder}
          </span>
          <CalendarDays className="size-4 shrink-0 opacity-60" aria-hidden />
        </button>
      </PopoverTrigger>
      <PopoverContent align="start" collisionPadding={12} className="z-[70] w-[19.5rem] max-w-[calc(100vw-1.5rem)] rounded-2xl p-3">
        <div className="mb-2 flex items-center justify-between">
          <button type="button" aria-label="Tháng trước" onClick={() => shift(-1)} className="grid size-11 place-items-center rounded-xl hover:bg-foreground/10">
            <ChevronLeft className="size-4" aria-hidden />
          </button>
          <p className="text-sm font-semibold" aria-live="polite">
            Tháng {cursor.month + 1}/{cursor.year}
          </p>
          <button type="button" aria-label="Tháng sau" onClick={() => shift(1)} className="grid size-11 place-items-center rounded-xl hover:bg-foreground/10">
            <ChevronRight className="size-4" aria-hidden />
          </button>
        </div>
        <div className="grid grid-cols-7 text-center text-xs text-muted-foreground" aria-hidden>
          {WEEKDAYS.map((d) => (
            <span key={d} className="py-1">
              {d}
            </span>
          ))}
        </div>
        <div className="grid grid-cols-7 gap-y-0.5">
          {weeks.flat().map((day, i) => {
            if (!day) return <span key={i} />;
            const iso = toIso(day);
            const disabled = Boolean(min && iso < min);
            const selected = iso === value;
            return (
              <button
                key={i}
                type="button"
                disabled={disabled}
                aria-pressed={selected}
                aria-label={day.toLocaleDateString("vi-VN", { day: "numeric", month: "long", year: "numeric" })}
                onClick={() => {
                  onChange(iso);
                  setOpen(false);
                }}
                className={cn(
                  "mx-auto grid size-10 place-items-center rounded-full text-sm tabular-nums transition-colors hover:bg-foreground/10 disabled:pointer-events-none disabled:opacity-30",
                  iso === today && !selected && "ring-1 ring-foreground/30",
                  selected && "bg-primary font-semibold text-primary-foreground hover:bg-primary",
                )}
              >
                {day.getDate()}
              </button>
            );
          })}
        </div>
        {value ? (
          <button
            type="button"
            onClick={() => {
              onChange("");
              setOpen(false);
            }}
            className="mt-2 flex h-11 w-full items-center justify-center gap-2 rounded-xl text-sm text-muted-foreground hover:bg-foreground/10"
          >
            <X className="size-4" aria-hidden /> Bỏ ngày (không hết hạn)
          </button>
        ) : null}
      </PopoverContent>
    </Popover>
  );
}
