import { motion } from "framer-motion";
import { SlidersHorizontal } from "lucide-react";
import { useState } from "react";

import { SettingsPanel } from "@/app/shell/SettingsPanel";
import { Drawer, DrawerContent, DrawerDescription, DrawerTitle, DrawerTrigger } from "@/components/ui/drawer";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";
import { press, spring } from "@/design/motion";
import { useMediaQuery } from "@/design/useMediaQuery";

type Props = { variant: "sidebar" | "tab" };

/** Popover on tablet/desktop, bottom sheet on phones. */
export function SettingsTrigger({ variant }: Props) {
  const desktop = useMediaQuery("(min-width: 768px)");
  const [open, setOpen] = useState(false);

  const button =
    variant === "sidebar" ? (
      <motion.button
        type="button"
        whileTap={press}
        transition={spring.snappy}
        aria-label="Cài đặt giao diện"
        title="Cài đặt giao diện"
        className="chrome-muted flex h-11 items-center justify-center gap-3 rounded-2xl px-3 text-sm hover:bg-ink/10"
      >
        <SlidersHorizontal className="size-5 shrink-0" aria-hidden />
      </motion.button>
    ) : (
      <motion.button
        type="button"
        whileTap={press}
        transition={spring.snappy}
        className="chrome-muted flex h-12 flex-1 flex-col items-center justify-center gap-0.5 rounded-2xl text-xs"
      >
        <SlidersHorizontal className="size-5" aria-hidden />
        Giao diện
      </motion.button>
    );

  if (desktop) {
    return (
      <Popover open={open} onOpenChange={setOpen}>
        <PopoverTrigger asChild>{button}</PopoverTrigger>
        <PopoverContent side="right" align="end" sideOffset={14} className="w-80 p-0">
          <SettingsPanel />
        </PopoverContent>
      </Popover>
    );
  }

  return (
    <Drawer open={open} onOpenChange={setOpen}>
      <DrawerTrigger asChild>{button}</DrawerTrigger>
      <DrawerContent>
        <DrawerTitle className="sr-only">Cài đặt giao diện</DrawerTitle>
        <DrawerDescription className="sr-only">Điều chỉnh độ trong suốt, độ mờ và chế độ màu.</DrawerDescription>
        <SettingsPanel />
      </DrawerContent>
    </Drawer>
  );
}
