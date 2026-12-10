import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { useState } from "react";
import { describe, expect, it, vi } from "vitest";

import { isReauthCancelled, useReauth, type Proof } from "./useReauth";
import { ApiError } from "@/shared/api/http";

vi.mock("@/modules/auth/passkeys", () => ({ isCancelled: () => false, passkeysApi: { reauth: vi.fn() } }));
const refreshSession = vi.fn().mockResolvedValue({});
vi.mock("@/shared/api/http", async (original) => ({
  ...(await original<typeof import("@/shared/api/http")>()),
  refreshSession: () => refreshSession(),
}));

const needProof = () => new ApiError("Confirm", 403, { error: { code: "reauth_required" } });

function Harness({ call }: { call: (proof?: Proof) => Promise<string> }) {
  const reauth = useReauth();
  const [out, setOut] = useState("");
  return (
    <div>
      <button onClick={() => reauth.run(call).then(setOut, (e: unknown) => setOut(isReauthCancelled(e) ? "cancelled" : String(e)))}>go</button>
      {reauth.prompt}
      <p data-testid="out">{out}</p>
    </div>
  );
}

describe("useReauth", () => {
  it("does not prompt when the server is satisfied, and passes other errors through", async () => {
    render(<Harness call={vi.fn().mockResolvedValueOnce("fresh")} />);
    fireEvent.click(screen.getByText("go"));
    await waitFor(() => expect(screen.getByTestId("out").textContent).toBe("fresh"));
    expect(screen.queryByLabelText("Mật khẩu hiện tại")).toBeNull();
  });

  it("asks for the password on reauth_required and retries with it", async () => {
    const call = vi.fn().mockRejectedValueOnce(needProof()).mockRejectedValueOnce(needProof()).mockResolvedValueOnce("done");
    render(<Harness call={call} />);
    fireEvent.click(screen.getByText("go"));
    fireEvent.change(await screen.findByLabelText("Mật khẩu hiện tại"), { target: { value: "hunter2-hunter2" } });
    fireEvent.click(screen.getByRole("button", { name: "Xác nhận" }));
    await waitFor(() => expect(screen.getByTestId("out").textContent).toBe("done"));
    expect(call).toHaveBeenLastCalledWith({ password: "hunter2-hunter2" });
  });

  it("renews the session first and does not prompt when that is enough", async () => {
    refreshSession.mockClear();
    const call = vi.fn().mockRejectedValueOnce(needProof()).mockResolvedValueOnce("done");
    render(<Harness call={call} />);
    fireEvent.click(screen.getByText("go"));
    await waitFor(() => expect(screen.getByTestId("out").textContent).toBe("done"));
    expect(refreshSession).toHaveBeenCalledTimes(1);
    expect(screen.queryByLabelText("Mật khẩu hiện tại")).toBeNull();
  });

  it("opens the prompt when the pre-prompt refresh is rate limited, and rethrows other errors", async () => {
    refreshSession.mockRejectedValueOnce(new ApiError("slow down", 429, { error: { code: "rate_limited" } }));
    const call = vi.fn().mockRejectedValueOnce(needProof()).mockResolvedValueOnce("done");
    const { unmount } = render(<Harness call={call} />);
    fireEvent.click(screen.getByText("go"));
    fireEvent.change(await screen.findByLabelText("Mật khẩu hiện tại"), { target: { value: "pw-pw-pw-pw" } });
    fireEvent.click(screen.getByRole("button", { name: "Xác nhận" }));
    await waitFor(() => expect(screen.getByTestId("out").textContent).toBe("done"));
    unmount();

    refreshSession.mockRejectedValueOnce(new ApiError("boom", 500, { error: { code: "server" } }));
    render(<Harness call={vi.fn().mockRejectedValueOnce(needProof())} />);
    fireEvent.click(screen.getByText("go"));
    await waitFor(() => expect(screen.getByTestId("out").textContent).toContain("boom"));
  });

  it("reports a cancel when the prompt is dismissed", async () => {
    render(<Harness call={vi.fn().mockRejectedValue(needProof())} />);
    fireEvent.click(screen.getByText("go"));
    fireEvent.click(await screen.findByRole("button", { name: "Huỷ" }));
    await waitFor(() => expect(screen.getByTestId("out").textContent).toBe("cancelled"));
  });
});
