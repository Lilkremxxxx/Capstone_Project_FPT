import { fireEvent, render, screen } from "@testing-library/react";
import { Play, Trash2 } from "lucide-react";
import { expect, it, vi } from "vitest";

import { ContextMenu } from "@/components/ui/context-menu";

it("opens on right-click, puts destructive items last and runs the chosen one", async () => {
  const run = vi.fn();
  render(
    <ContextMenu
      items={[
        { label: "Xoá", icon: Trash2, destructive: true, onSelect: vi.fn() },
        { label: "Chạy", icon: Play, onSelect: run },
      ]}
    >
      <div>row</div>
    </ContextMenu>,
  );
  fireEvent.contextMenu(screen.getByText("row"));
  const items = await screen.findAllByRole("menuitem");
  expect(items.map((i) => i.textContent?.trim())).toEqual(["Chạy", "Xoá"]);
  fireEvent.click(items[0]);
  expect(run).toHaveBeenCalledOnce();
});

it("leaves the browser menu alone when there is nothing to offer", () => {
  render(
    <ContextMenu items={[]}>
      <div>row</div>
    </ContextMenu>,
  );
  expect(fireEvent.contextMenu(screen.getByText("row"))).toBe(true); // not prevented
});
