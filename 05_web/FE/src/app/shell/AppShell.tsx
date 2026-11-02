import { AnimatePresence, motion } from "framer-motion";
import { useLocation, useOutlet } from "react-router-dom";

import { Sidebar } from "@/app/shell/Sidebar";
import { TabBar } from "@/app/shell/TabBar";
import { useSlowDeviceGuard } from "@/app/shell/useSlowDeviceGuard";
import { pageVariants } from "@/design/motion";
import { NotificationBell } from "@/modules/notifications/NotificationBell";

export function AppShell() {
  const location = useLocation();
  const outlet = useOutlet();
  const slow = useSlowDeviceGuard();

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
      {slow.notice ? (
        <div role="status" className="glass-pop fixed bottom-24 left-1/2 z-40 flex max-w-[92vw] -translate-x-1/2 items-center gap-3 rounded-2xl px-4 py-3 text-sm md:bottom-6">
          <span>Máy hơi chậm nên đã tắt nền động. Bật lại ở Giao diện (cài đặt) nếu muốn.</span>
          <button onClick={slow.dismiss} className="rounded-lg px-2 py-1 font-medium underline">Đóng</button>
        </div>
      ) : null}
      <TabBar />
    </div>
  );
}
