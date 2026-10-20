import { motion } from "framer-motion";
import { TrendingUp } from "lucide-react";
import type { ReactNode } from "react";
import { Link } from "react-router-dom";

import { spring } from "@/design/motion";

type Props = { title: string; subtitle: string; children: ReactNode; footer?: ReactNode };

export function AuthLayout({ title, subtitle, children, footer }: Props) {
  return (
    <div className="grid min-h-dvh place-items-center p-4">
      <motion.div
        initial={{ opacity: 0, y: 24, scale: 0.97 }}
        animate={{ opacity: 1, y: 0, scale: 1, transition: spring.soft }}
        className="glass-card w-full max-w-md rounded-4xl p-7 md:p-9"
      >
        <div className="mb-6 flex items-center gap-3">
          <span className="grid size-11 place-items-center rounded-2xl bg-primary/15 text-primary">
            <TrendingUp className="size-5" aria-hidden />
          </span>
          <div>
            <p className="text-sm font-semibold leading-tight">FinSTAR Console</p>
            <p className="text-xs text-muted-foreground">minipc · 48 mã HOSE</p>
          </div>
        </div>
        <h1 className="text-2xl font-semibold tracking-tight">{title}</h1>
        <p className="mt-1 text-muted-foreground">{subtitle}</p>
        <div className="mt-6">{children}</div>
        {footer ? <p className="mt-6 text-sm text-muted-foreground">{footer}</p> : null}
        <p className="mt-4 text-xs text-muted-foreground"><Link to="/privacy" className="underline underline-offset-4">Quyền riêng tư</Link> · <Link to="/terms" className="underline underline-offset-4">Điều khoản</Link></p>
      </motion.div>
    </div>
  );
}
