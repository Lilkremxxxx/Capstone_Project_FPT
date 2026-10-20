import { AnimatePresence, motion } from "framer-motion";
import { useLocation, useOutlet } from "react-router-dom";

import { Sidebar } from "@/app/shell/Sidebar";
import { TabBar } from "@/app/shell/TabBar";
import { pageVariants } from "@/design/motion";
import { NotificationBell } from "@/modules/notifications/NotificationBell";

export function AppShell() {
  const location = useLocation();
  const outlet = useOutlet();

  return (
    <div className="flex h-dvh gap-3 p-3 lg:gap-4 lg:p-4">
      <a
        href="#main"
        className="sr-only focus:not-sr-only focus:fixed focus:left-4 focus:top-4 focus:z-50 focus:rounded-xl focus:bg-white focus:px-4 focus:py-2 focus:text-black"
      >
        Bỏ qua điều hướng
      </a>
      <Sidebar />
      <main id="main" className="glass-panel relative min-w-0 flex-1 overflow-hidden rounded-4xl">
        <NotificationBell />
        <div className="h-full overflow-y-auto overscroll-contain pb-28 md:pb-0">
          <AnimatePresence mode="wait" initial={false}>
            <motion.div
              key={location.pathname}
              variants={pageVariants}
              initial="initial"
              animate="animate"
              exit="exit"
            >
              {outlet}
            </motion.div>
          </AnimatePresence>
        </div>
      </main>
      <TabBar />
    </div>
  );
}
