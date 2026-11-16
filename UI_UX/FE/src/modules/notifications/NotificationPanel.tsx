import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Check, Copy, Settings2 } from "lucide-react";
import { useState } from "react";

import { useAuth } from "@/app/providers/AuthProvider";
import { useCanSeeInternal } from "@/app/providers/internal";
import { Button } from "@/components/ui/button";
import { FilterChips } from "@/components/ui/filter-chips";
import { ContextMenu, copyItem } from "@/components/ui/context-menu";
import { Switch } from "@/components/ui/switch";
import { cn } from "@/lib/utils";
import {
  CATEGORY_LABEL,
  isCategoryVisible,
  notificationsApi,
  timeAgo,
  type AppNotification,
  type NotificationSettings,
  type Severity,
} from "@/modules/notifications/api";

const DOT: Record<Severity, string> = { info: "bg-sky-400", warn: "bg-amber-400", critical: "bg-red-500" };
const SEVERITY_LABEL: Record<Severity, string> = { info: "Thông tin", warn: "Cảnh báo", critical: "Nghiêm trọng" };

function Row({ n, onRead }: { n: AppNotification; onRead: (id: string) => void }) {
  return (
    <ContextMenu
      items={[
        { label: "Đánh dấu đã đọc", icon: Check, disabled: n.read, onSelect: () => onRead(n.id) },
        copyItem("Sao chép nội dung", [n.title, n.body].filter(Boolean).join("\n"), Copy),
      ]}
    >
      <li>
        <button
          type="button"
          onClick={() => !n.read && onRead(n.id)}
          className={cn(
            "flex w-full min-h-11 items-start gap-3 rounded-xl px-3 py-2.5 text-left transition-colors hover:bg-foreground/10",
            n.read && "opacity-60",
          )}
        >
          <span className={cn("mt-1.5 size-2.5 shrink-0 rounded-full", DOT[n.severity])} aria-hidden />
          <span className="min-w-0 flex-1">
            <span className="sr-only">{SEVERITY_LABEL[n.severity]}: </span>
            <span className={cn("block break-words text-sm", !n.read && "font-semibold")}>{n.title}</span>
            {n.body ? <span className="block break-words text-xs text-muted-foreground">{n.body}</span> : null}
            <span className="block text-xs text-muted-foreground">{timeAgo(n.created_at)}</span>
          </span>
        </button>
      </li>
    </ContextMenu>
  );
}

function Settings({ settings }: { settings: NotificationSettings }) {
  const queryClient = useQueryClient();
  const { user } = useAuth();
  const canSeeInternal = useCanSeeInternal();
  const [note, setNote] = useState<string | null>(null);
  const save = useMutation({
    mutationFn: notificationsApi.saveSettings,
    onSuccess: (data) => queryClient.setQueryData(["notifications", "settings"], data),
  });
  const test = useMutation({
    mutationFn: notificationsApi.test,
    onSuccess: (r) => {
      setNote(r.telegram_configured ? "Đã gửi thử (web + Telegram)." : "Đã gửi thử lên chuông. Telegram chưa cấu hình.");
      void queryClient.invalidateQueries({ queryKey: ["notifications"] });
    },
  });

  const visibleCategories = settings.categories.filter((c) => isCategoryVisible(c, canSeeInternal));

  return (
    <div className="space-y-3 border-t border-foreground/10 p-3">
      {visibleCategories.map((c) => (
        <label key={c} className="flex min-h-11 items-center justify-between gap-3 text-sm">
          {CATEGORY_LABEL[c] ?? c}
          <Switch
            aria-label={CATEGORY_LABEL[c] ?? c}
            checked={!settings.muted.includes(c)}
            onCheckedChange={(on) =>
              save.mutate({
                telegram: settings.telegram,
                muted: on ? settings.muted.filter((m) => m !== c) : [...settings.muted, c],
              })
            }
          />
        </label>
      ))}
      <label className="flex min-h-11 items-center justify-between gap-3 border-t border-foreground/10 pt-3 text-sm">
        <span>
          Gửi cả qua Telegram
          {!settings.telegram_configured ? <span className="block text-xs text-muted-foreground">Thông báo qua bot chưa được bật.</span> : null}
        </span>
        <Switch
          aria-label="Gửi qua Telegram"
          checked={settings.telegram}
          onCheckedChange={(on) => save.mutate({ muted: settings.muted, telegram: on })}
        />
      </label>
      {user?.is_superuser ? (
        <Button variant="outline" className="h-11 w-full rounded-xl" disabled={test.isPending} onClick={() => test.mutate()}>
          Gửi thông báo thử
        </Button>
      ) : null}
      {note ? (
        <p role="status" className="text-xs text-muted-foreground">
          {note}
        </p>
      ) : null}
    </div>
  );
}

export function NotificationPanel() {
  const queryClient = useQueryClient();
  const canSeeInternal = useCanSeeInternal();
  const [showSettings, setShowSettings] = useState(false);
  const [unreadOnly, setUnreadOnly] = useState<"all" | "unread">("all");
  const list = useQuery({ queryKey: ["notifications"], queryFn: notificationsApi.list, refetchInterval: 15_000 });
  const settings = useQuery({
    queryKey: ["notifications", "settings"],
    queryFn: notificationsApi.settings,
    enabled: showSettings,
  });
  const refresh = () => void queryClient.invalidateQueries({ queryKey: ["notifications"], exact: true });
  const read = useMutation({ mutationFn: notificationsApi.read, onSuccess: refresh });
  const readAll = useMutation({ mutationFn: notificationsApi.readAll, onSuccess: refresh });
  const items = (list.data?.items ?? []).filter((n) => isCategoryVisible(n.kind.split(".")[0], canSeeInternal));

  return (
    <div className="flex max-h-[70dvh] flex-col">
      <div className="flex items-center justify-between gap-2 p-3 pb-1">
        <h2 className="text-base font-semibold">Thông báo</h2>
        <div className="flex items-center gap-1">
          <Button
            variant="ghost"
            className="h-11 rounded-xl px-3 text-sm"
            disabled={!list.data?.unread || readAll.isPending}
            onClick={() => readAll.mutate()}
          >
            Đọc hết
          </Button>
          <Button
            variant="ghost"
            size="icon"
            className="size-11 rounded-xl"
            aria-label="Cài đặt thông báo"
            aria-pressed={showSettings}
            onClick={() => setShowSettings((v) => !v)}
          >
            <Settings2 aria-hidden />
          </Button>
        </div>
      </div>
      <div className="px-3 pb-2">
        <FilterChips
          label="Lọc thông báo"
          value={unreadOnly}
          onChange={setUnreadOnly}
          options={[
            { value: "all", label: "Tất cả", count: items.length },
            { value: "unread", label: "Chưa đọc", count: items.filter((n) => !n.read).length },
          ]}
        />
      </div>
      <div className="min-h-0 flex-1 overflow-y-auto overscroll-contain px-1 pb-2">
        {list.isLoading ? <div className="surface m-2 h-16 animate-pulse" aria-hidden /> : null}
        {!list.isLoading && items.length === 0 ? <p className="p-6 text-center text-sm text-muted-foreground">Chưa có thông báo nào.</p> : null}
        <ul>
          {items
            .filter((n) => unreadOnly === "all" || !n.read)
            .map((n) => (
              <Row key={n.id} n={n} onRead={(id) => read.mutate(id)} />
            ))}
        </ul>
        {showSettings && settings.data ? <Settings settings={settings.data} /> : null}
      </div>
    </div>
  );
}
