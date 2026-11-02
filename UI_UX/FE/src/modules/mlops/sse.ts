import { getAccessToken } from "@/modules/auth/session";
import { env } from "@/shared/config/env";

export type SseEvent = { event: string; data: string; id?: string };

/** Split a text buffer into complete SSE events (blank-line terminated); `rest` holds the unfinished tail. */
export function parseSseChunk(buffer: string): { events: SseEvent[]; rest: string } {
  const blocks = buffer.split(/\n\n/);
  const rest = blocks.pop() ?? "";
  const events: SseEvent[] = [];
  for (const block of blocks) {
    const ev: SseEvent = { event: "message", data: "" };
    const data: string[] = [];
    for (const line of block.split("\n")) {
      if (!line || line.startsWith(":")) continue; // comment / ping
      const i = line.indexOf(":");
      const field = i < 0 ? line : line.slice(0, i);
      const value = i < 0 ? "" : line.slice(i + 1).replace(/^ /, "");
      if (field === "event") ev.event = value;
      else if (field === "data") data.push(value);
      else if (field === "id") ev.id = value;
    }
    if (data.length) events.push({ ...ev, data: data.join("\n") });
  }
  return { events, rest };
}

/** EventSource cannot send the bearer header, so read the stream with fetch. Returns an abort function. */
export function subscribeSse(path: string, onEvent: (e: SseEvent) => void, onClose?: () => void): () => void {
  const ctrl = new AbortController();
  let attempts = 0;
  const run = async () => {
    try {
      const r = await fetch(`${env.apiBaseUrl}${path}`, { headers: { Authorization: `Bearer ${getAccessToken() ?? ""}` }, credentials: "include", signal: ctrl.signal });
      if (!r.ok || !r.body) throw new Error(`HTTP ${r.status}`);
      const reader = r.body.getReader();
      const dec = new TextDecoder();
      let buf = "";
      for (;;) {
        const { value, done } = await reader.read();
        if (done) break;
        buf += dec.decode(value, { stream: true });
        const parsed = parseSseChunk(buf);
        buf = parsed.rest;
        parsed.events.forEach(onEvent);
      }
      onClose?.();
    } catch (e) {
      if (ctrl.signal.aborted) return;
      if (attempts++ < 1) setTimeout(run, 2000); // reconnect once
      else onClose?.();
      void e;
    }
  };
  void run();
  return () => ctrl.abort();
}
