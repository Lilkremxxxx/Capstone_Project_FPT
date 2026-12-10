import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

/** The URL if it is plain http(s), else null: data from the crawler must never become a javascript: or data: link. */
export function safeUrl(url: string | null | undefined): string | null {
  if (!url) return null;
  try {
    const u = new URL(url);
    return u.protocol === "http:" || u.protocol === "https:" ? u.href : null;
  } catch {
    return null;
  }
}

/** "trong 2 giờ" / "3 phút trước" relative to `now`. */
export function relativeTime(iso: string | null, now: number = Date.now()): string {
  if (!iso) return "–";
  const diff = (new Date(iso).getTime() - now) / 1000;
  const abs = Math.abs(diff);
  const unit = abs < 90 ? [Math.round(abs), "giây"] : abs < 5400 ? [Math.round(abs / 60), "phút"] : abs < 129600 ? [Math.round(abs / 3600), "giờ"] : [Math.round(abs / 86400), "ngày"];
  return diff >= 0 ? `trong ${unit[0]} ${unit[1]}` : `${unit[0]} ${unit[1]} trước`;
}

export function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  const units = ["KB", "MB", "GB", "TB"];
  let value = bytes / 1024;
  let i = 0;
  while (value >= 1024 && i < units.length - 1) {
    value /= 1024;
    i++;
  }
  return `${value.toFixed(value >= 10 ? 0 : 1)} ${units[i]}`;
}
