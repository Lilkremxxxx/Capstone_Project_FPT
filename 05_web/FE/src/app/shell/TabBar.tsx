import { motion } from "framer-motion";
import { MoreHorizontal } from "lucide-react";
import { NavLink, useLocation } from "react-router-dom";

import { useVisibleNav } from "@/app/shell/nav";
import { SettingsTrigger } from "@/app/shell/SettingsTrigger";
import { Drawer, DrawerContent, DrawerTitle, DrawerTrigger } from "@/components/ui/drawer";
import { press, spring } from "@/design/motion";
import { cn } from "@/lib/utils";

const PRIMARY = 4; // the first four sections get a tab; the rest live behind "Thêm"

/** Floating bottom bar for phones: four tabs, a "Thêm" sheet for the rest, and settings. */
export function TabBar() {
  const items = useVisibleNav();
  const { pathname } = useLocation();
  const main = items.slice(0, PRIMARY), rest = items.slice(PRIMARY);
  const restActive = rest.some((i) => pathname.startsWith(i.to));

  const pill = (isActive: boolean, label: string, Icon: typeof MoreHorizontal) => (
    <motion.span whileTap={press} transition={spring.snappy} className={cn("relative flex h-12 flex-col items-center justify-center gap-0.5 rounded-2xl text-xs font-medium", !isActive && "chrome-muted")}>
      {isActive && <motion.span layoutId="tab-pill" transition={spring.soft} className="glow absolute inset-0 rounded-2xl border border-ink/25 bg-ink/15" />}
      <Icon className="relative size-5" aria-hidden />
      <span className="relative">{label}</span>
    </motion.span>
  );

  return (
    <nav aria-label="Điều hướng" className="glass-chrome fixed inset-x-3 z-30 flex items-center gap-1 rounded-[28px] p-1.5 md:hidden" style={{ bottom: "max(0.75rem, env(safe-area-inset-bottom))" }}>
      {main.map(({ to, label, icon, end }) => (
        <NavLink key={to} to={to} end={end} className="block flex-1 rounded-2xl">{({ isActive }) => pill(isActive, label, icon)}</NavLink>
      ))}
      {rest.length ? (
        <Drawer>
          <DrawerTrigger className="block flex-1 rounded-2xl" aria-label="Thêm mục">{pill(restActive, "Thêm", MoreHorizontal)}</DrawerTrigger>
          <DrawerContent>
            <DrawerTitle className="px-5 pt-4 text-sm text-muted-foreground">Mục khác</DrawerTitle>
            <ul className="grid grid-cols-2 gap-2 p-5">
              {rest.map(({ to, label, icon: Icon }) => (
                <li key={to}><NavLink to={to} className={({ isActive }) => cn("flex items-center gap-3 rounded-2xl border border-foreground/10 p-4 text-sm font-medium", isActive && "bg-foreground/15")}><Icon className="size-5" aria-hidden />{label}</NavLink></li>
              ))}
            </ul>
          </DrawerContent>
        </Drawer>
      ) : null}
      <SettingsTrigger variant="tab" />
    </nav>
  );
}
