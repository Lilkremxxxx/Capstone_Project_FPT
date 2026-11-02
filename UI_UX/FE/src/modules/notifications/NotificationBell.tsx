import { useQuery } from "@tanstack/react-query";
import { Bell } from "lucide-react";
import { useState } from "react";

import { Drawer, DrawerContent, DrawerDescription, DrawerTitle, DrawerTrigger } from "@/components/ui/drawer";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";
import { useMediaQuery } from "@/design/useMediaQuery";
import { notificationsApi } from "@/modules/notifications/api";
import { NotificationPanel } from "@/modules/notifications/NotificationPanel";

/** Floating bell at the top-right of the main panel. Popover on tablet/desktop, bottom sheet on phones. */
export function NotificationBell() {
  const desktop = useMediaQuery("(min-width: 768px)");
  const [open, setOpen] = useState(false);
  const { data } = useQuery({ queryKey: ["notifications"], queryFn: notificationsApi.list, refetchInterval: 15_000 });
  const unread = data?.unread ?? 0;

  const button = (
    <button
      type="button"
      aria-label={unread ? `Thông báo, ${unread} chưa đọc` : "Thông báo"}
      className="glass-chrome chrome-muted relative grid size-11 place-items-center rounded-full hover:bg-ink/10"
    >
      <Bell className="size-5" aria-hidden />
      {unread > 0 ? (
        <span
          aria-hidden
          className="absolute -right-0.5 -top-0.5 grid min-w-5 place-items-center rounded-full bg-red-500 px-1 text-[11px] font-semibold leading-5 text-white"
        >
          {unread > 99 ? "99+" : unread}
        </span>
      ) : null}
    </button>
  );

  return (
    <div className="absolute right-4 top-4 z-20">
      {desktop ? (
        <Popover open={open} onOpenChange={setOpen}>
          <PopoverTrigger asChild>{button}</PopoverTrigger>
          <PopoverContent side="bottom" align="end" sideOffset={10} className="w-96 p-0">
            <NotificationPanel />
          </PopoverContent>
        </Popover>
      ) : (
        <Drawer open={open} onOpenChange={setOpen}>
          <DrawerTrigger asChild>{button}</DrawerTrigger>
          <DrawerContent>
            <DrawerTitle className="sr-only">Thông báo</DrawerTitle>
            <DrawerDescription className="sr-only">Danh sách cảnh báo và cài đặt thông báo.</DrawerDescription>
            <NotificationPanel />
          </DrawerContent>
        </Drawer>
      )}
    </div>
  );
}
