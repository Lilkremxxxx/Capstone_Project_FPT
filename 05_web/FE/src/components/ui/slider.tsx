import * as React from "react";
import * as SliderPrimitive from "@radix-ui/react-slider";

import { cn } from "@/lib/utils";

const Slider = React.forwardRef<
  React.ElementRef<typeof SliderPrimitive.Root>,
  React.ComponentPropsWithoutRef<typeof SliderPrimitive.Root>
>(({ className, "aria-label": ariaLabel, ...props }, ref) => (
  <SliderPrimitive.Root
    ref={ref}
    className={cn("relative flex h-8 w-full touch-none select-none items-center", className)}
    {...props}
  >
    {/* Glass groove: a frosted inset track with a softly lit fill, matching the .surface / .glass-pop material. */}
    <SliderPrimitive.Track className="relative h-2.5 w-full grow overflow-hidden rounded-full border border-[color:var(--glass-border)] bg-foreground/10 shadow-[inset_0_1px_3px_rgb(0_0_0/0.18)] backdrop-blur-sm">
      <SliderPrimitive.Range className="absolute h-full rounded-full bg-gradient-to-r from-foreground/20 to-foreground/60" />
    </SliderPrimitive.Track>
    <SliderPrimitive.Thumb aria-label={ariaLabel} className="block size-6 rounded-full border border-foreground/20 bg-white/70 shadow-[var(--glass-hi),0_2px_10px_rgb(30_41_70/0.35)] dark:border-[color:var(--glass-border)] ring-offset-background backdrop-blur-md transition-[transform,background-color] hover:scale-110 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-50 dark:bg-white/25" />
  </SliderPrimitive.Root>
));
Slider.displayName = SliderPrimitive.Root.displayName;

export { Slider };
