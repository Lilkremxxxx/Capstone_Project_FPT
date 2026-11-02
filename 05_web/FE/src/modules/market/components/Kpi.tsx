import { motion } from "framer-motion";
import type { ReactNode } from "react";

import { itemVariants } from "@/design/motion";
import { Sparkline } from "@/modules/market/components/Sparkline";

export function Kpi({ label, value, delta, deltaClass = "text-muted-foreground", spark, tone }: { label: string; value: ReactNode; delta?: ReactNode; deltaClass?: string; spark?: number[]; tone?: "up" | "down" | "flat" }) {
  return (
    <motion.div variants={itemVariants} className="surface relative overflow-hidden p-4">
      <div className="text-xs text-muted-foreground">{label}</div>
      <div className="mt-1 font-mono text-lg font-semibold tracking-tight md:text-xl">{value}</div>
      {delta ? <div className={`mt-0.5 text-xs ${deltaClass}`}>{delta}</div> : null}
      {spark?.length ? <Sparkline values={spark} tone={tone} className="absolute bottom-0 right-0 h-9 w-28 opacity-70" /> : null}
    </motion.div>
  );
}
