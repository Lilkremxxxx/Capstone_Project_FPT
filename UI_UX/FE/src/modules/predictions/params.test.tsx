import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter, useLocation, useSearchParams } from "react-router-dom";
import { describe, expect, it } from "vitest";

import { patchParams } from "./params";

function Harness() {
  const [, setParams] = useSearchParams();
  const { search } = useLocation();
  return (
    <div>
      <button onClick={() => patchParams(setParams, { ticker: "VNM", date: "", session: "" })}>ticker</button>
      <button onClick={() => patchParams(setParams, { unlock: "1", date: "" })}>unlock</button>
      <button onClick={() => patchParams(setParams, { unlock: "", date: "" })}>lock</button>
      <p data-testid="search">{search}</p>
    </div>
  );
}

const open = (search: string) =>
  render(
    <MemoryRouter initialEntries={[`/app/predictions${search}`]}>
      <Harness />
    </MemoryRouter>,
  );
const query = () => new URLSearchParams(screen.getByTestId("search").textContent ?? "");

describe("patchParams", () => {
  it("changing the ticker sets it and clears date and session in one go", () => {
    open("?ticker=FPT&date=2026-01-02&session=2026-12-01&view=val");
    fireEvent.click(screen.getByText("ticker"));
    const q = query();
    expect(q.get("ticker")).toBe("VNM");
    expect(q.has("date")).toBe(false);
    expect(q.has("session")).toBe(false);
    expect(q.get("view")).toBe("val"); // untouched keys survive
  });

  it("the unlock toggle sets and clears unlock and clears date", () => {
    open("?ticker=FPT&date=2026-01-02");
    fireEvent.click(screen.getByText("unlock"));
    expect(query().get("unlock")).toBe("1");
    expect(query().has("date")).toBe(false);
    fireEvent.click(screen.getByText("lock"));
    expect(query().has("unlock")).toBe(false);
    expect(query().get("ticker")).toBe("FPT");
  });
});
