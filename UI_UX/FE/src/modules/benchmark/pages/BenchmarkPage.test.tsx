import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { fireEvent, render, screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { BenchmarkPage } from "./BenchmarkPage";

describe("BenchmarkPage", () => {
  it("expands the explanations right under the clicked row", async () => {
    render(<QueryClientProvider client={new QueryClient()}><BenchmarkPage /></QueryClientProvider>);
    const open = await screen.findByRole("button", { name: "FPT" });
    fireEvent.click(open);
    const row = open.closest("tr")!;
    const detail = row.nextElementSibling as HTMLElement;
    expect((await within(detail).findAllByText(/Luận điểm chính:/)).length).toBeGreaterThan(0);
    expect(within(detail).getAllByText(/<b>đặc biệt<\/b>/).length).toBeGreaterThan(0); // text, not parsed HTML
    expect(open.getAttribute("aria-expanded")).toBe("true");
    fireEvent.click(open);
    expect(row.nextElementSibling?.querySelector("section")).toBeNull();
    expect(open.getAttribute("aria-expanded")).toBe("false");
    fireEvent.click(open);
    fireEvent.click(await screen.findByText("▲ Thu gọn"));
    expect(row.nextElementSibling?.querySelector("section")).toBeNull();
  });
});
