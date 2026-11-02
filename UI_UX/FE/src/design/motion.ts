import type { Transition, Variants } from "framer-motion";

// One place for every spring so the whole app feels like a single physical system.
export const spring = {
  soft: { type: "spring", stiffness: 380, damping: 36, mass: 0.9 },
  snappy: { type: "spring", stiffness: 520, damping: 38, mass: 0.8 },
  sheet: { type: "spring", stiffness: 300, damping: 34, mass: 1 },
} satisfies Record<string, Transition>;

// Exits are faster than enters: the UI should get out of the way.
export const exitTransition = { duration: 0.14, ease: [0.4, 0, 1, 1] } satisfies Transition;

export const press = { scale: 0.96 };

export const pageVariants: Variants = {
  initial: { opacity: 0, y: 10 },
  animate: { opacity: 1, y: 0, transition: spring.soft },
  exit: { opacity: 0, y: -4, transition: exitTransition },
};

export const listVariants: Variants = {
  initial: {},
  animate: { transition: { staggerChildren: 0.05, delayChildren: 0.04 } },
};

export const itemVariants: Variants = {
  initial: { opacity: 0, y: 12, scale: 0.98 },
  animate: { opacity: 1, y: 0, scale: 1, transition: spring.soft },
};
