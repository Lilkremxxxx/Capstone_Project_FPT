import * as ContextMenuPrimitive from "@radix-ui/react-context-menu";
import type { LucideIcon } from "lucide-react";
import type { ReactNode } from "react";

import { cn } from "@/lib/utils";

export type MenuItem = {
  label: string;
  icon: LucideIcon;
  onSelect: () => void;
  disabled?: boolean;
  destructive?: boolean;
};

/**
 * Right-click (long-press on touch, Menu key / Shift+F10 on keyboard) menu for one row.
 * The child must accept a ref (a DOM element or motion.*). Destructive items go last, below a separator.
 * With no items the browser's own menu is left alone.
 */
export function ContextMenu({ items, children }: { items: MenuItem[]; children: ReactNode }) {
  if (items.length === 0) return children;
  const safe = items.filter((i) => !i.destructive);
  const danger = items.filter((i) => i.destructive);
  return (
    <ContextMenuPrimitive.Root>
      <ContextMenuPrimitive.Trigger asChild>{children}</ContextMenuPrimitive.Trigger>
      <ContextMenuPrimitive.Portal>
        <ContextMenuPrimitive.Content
          collisionPadding={8}
          className="glass-pop z-50 min-w-52 rounded-xl p-1.5 outline-none duration-150 data-[state=open]:animate-in data-[state=open]:fade-in-0 data-[state=open]:zoom-in-95"
        >
          {safe.map(row)}
          {safe.length > 0 && danger.length > 0 ? (
            <ContextMenuPrimitive.Separator className="my-1 h-px bg-foreground/10" />
          ) : null}
          {danger.map(row)}
        </ContextMenuPrimitive.Content>
      </ContextMenuPrimitive.Portal>
    </ContextMenuPrimitive.Root>
  );
}

function row({ label, icon: Icon, onSelect, disabled, destructive }: MenuItem) {
  return (
    <ContextMenuPrimitive.Item
      key={label}
      disabled={disabled}
      onSelect={onSelect}
      className={cn(
        "flex h-10 cursor-default select-none items-center gap-2 rounded-lg px-3 text-sm outline-none data-[disabled]:pointer-events-none data-[highlighted]:bg-foreground/10 data-[disabled]:opacity-40",
        destructive && "text-destructive",
      )}
    >
      <Icon className="size-4" aria-hidden /> {label}
    </ContextMenuPrimitive.Item>
  );
}

/** A "copy to clipboard" item; the clipboard API needs a secure context, which production (https) and localhost are. */
export function copyItem(label: string, text: string, icon: LucideIcon): MenuItem {
  return { label, icon, onSelect: () => void navigator.clipboard?.writeText(text) };
}
