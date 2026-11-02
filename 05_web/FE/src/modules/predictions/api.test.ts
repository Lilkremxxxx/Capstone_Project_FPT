import { expect, it } from "vitest";

import { confusion, labelText, labelTone } from "@/modules/predictions/api";

it("maps labels and counts the confusion matrix", () => {
  expect(labelText(1)).toBe("MẠNH HƠN");
  expect(labelText(-1)).toBe("NGANG");
  expect(labelTone(0)).toBe("down");
  const c = confusion([{ label_direction: 1, pred_label: 1 }, { label_direction: 0, pred_label: 1 }, { label_direction: -1, pred_label: -1 }, { label_direction: null, pred_label: 0 }]);
  expect(c.n).toBe(3);
  expect(c.accuracy).toBeCloseTo(2 / 3);
  expect(c.matrix[1][2]).toBe(1); // true DOWN predicted UP
});
