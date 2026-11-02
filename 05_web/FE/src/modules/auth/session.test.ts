import { afterEach, describe, expect, it } from "vitest";

import { clearAccessToken, getAccessToken, setAccessToken } from "@/modules/auth/session";

describe("access token session store", () => {
  afterEach(() => {
    clearAccessToken();
  });

  it("stores and clears the access token in memory", () => {
    setAccessToken("demo-token");
    expect(getAccessToken()).toBe("demo-token");
    clearAccessToken();
    expect(getAccessToken()).toBeNull();
  });
});
