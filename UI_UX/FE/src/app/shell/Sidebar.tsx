import { motion } from "framer-motion";
import { LogOut } from "lucide-react";
import { NavLink } from "react-router-dom";

import { useAuth } from "@/app/providers/AuthProvider";
import { useVisibleNav } from "@/app/shell/nav";
import { SettingsTrigger } from "@/app/shell/SettingsTrigger";
import { press, spring } from "@/design/motion";
import { cn } from "@/lib/utils";

function initials(name: string | undefined) {
  return (name ?? "?")
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase())
    .join("");
}

/** Icon rail (DESIGN.md) from md up, hidden on phones (the tab bar takes over). Labels live in tooltips. */
export function Sidebar() {
  const { user, logout } = useAuth();
  const items = useVisibleNav();

  return (
    <aside className="glass-chrome hidden w-[76px] shrink-0 flex-col rounded-4xl p-3 md:flex">
      <div
        className="grid size-11 shrink-0 place-items-center rounded-2xl border border-ink/20 bg-ink/10"
        title="FinSTAR Console · minipc · 48 mã HOSE"
      >
        <img src="/logo-128.png" alt="" width={28} height={28} className="size-7 object-contain" />
        <span className="sr-only">FinSTAR Console · minipc · 48 mã HOSE</span>
      </div>

      <nav aria-label="Điều hướng chính" className="mt-6 flex flex-col gap-1">
        {items.map(({ to, label, icon: Icon, end }) => (
          <NavLink key={to} to={to} end={end} aria-label={label} title={label} className="block rounded-2xl">
            {({ isActive }) => (
              <motion.span
                whileTap={press}
                transition={spring.snappy}
                className={cn(
                  "relative flex h-11 items-center justify-center rounded-2xl px-3 text-sm font-medium",
                  !isActive && "chrome-muted hover:bg-ink/10",
                )}
              >
                {isActive && (
                  <motion.span
                    layoutId="nav-pill"
                    transition={spring.soft}
                    className="glow absolute inset-0 rounded-2xl border border-ink/25 bg-ink/15"
                  />
                )}
                <Icon className="relative size-5 shrink-0" aria-hidden />
              </motion.span>
            )}
          </NavLink>
        ))}
      </nav>

      <div className="mt-auto flex flex-col gap-2">
        <SettingsTrigger variant="sidebar" />
        <div
          className="flex items-center justify-center rounded-2xl border border-ink/15 bg-ink/10 p-2"
          title={`${user?.full_name ?? ""} · ${user?.email ?? ""}`}
        >
          <span className="grid size-9 shrink-0 place-items-center rounded-full bg-ink/20 text-sm font-semibold" aria-hidden>
            {initials(user?.full_name)}
          </span>
          <span className="sr-only">{user?.email}</span>
        </div>
        <motion.button
          type="button"
          whileTap={press}
          transition={spring.snappy}
          onClick={() => void logout()}
          aria-label="Đăng xuất"
          title="Đăng xuất"
          className="chrome-muted flex h-11 items-center justify-center rounded-2xl px-3 text-sm hover:bg-ink/10"
        >
          <LogOut className="size-5 shrink-0" aria-hidden />
        </motion.button>
      </div>
    </aside>
  );
}
