import { http, HttpResponse } from "msw";
import { afterEach, describe, expect, it } from "vitest";

import { clearAccessToken, getAccessToken, setAccessToken } from "@/modules/auth/session";
import { ApiError, apiRequest } from "@/shared/api/http";
import { server } from "@/test/server";

const BASE = "http://localhost:3000/api/v1";

const refreshOk = (counter: { n: number }) =>
  http.post(`${BASE}/auth/refresh`, () => {
    counter.n += 1;
    return HttpResponse.json({ access_token: "new-token", token_type: "bearer", user: {}, permissions: [] });
  });

const needsNewToken = http.get(`${BASE}/things`, ({ request }) =>
  request.headers.get("authorization") === "Bearer new-token"
    ? HttpResponse.json({ ok: true })
    : HttpResponse.json({ error: { code: "invalid_token", message: "expired" } }, { status: 401 }),
);

describe("apiRequest token renewal", () => {
  afterEach(() => clearAccessToken());

  it("renews an expired access token once and replays the request", async () => {
    setAccessToken("expired");
    const refreshes = { n: 0 };
    server.use(refreshOk(refreshes), needsNewToken);

    await expect(apiRequest("/things")).resolves.toEqual({ ok: true });
    expect(refreshes.n).toBe(1);
    expect(getAccessToken()).toBe("new-token");
  });

  it("shares a single refresh between parallel requests", async () => {
    setAccessToken("expired");
    const refreshes = { n: 0 };
    server.use(refreshOk(refreshes), needsNewToken);

    await Promise.all([apiRequest("/things"), apiRequest("/things"), apiRequest("/things")]);
    expect(refreshes.n).toBe(1);
  });

  it("retries a refresh that lost a race with another tab once, then succeeds", async () => {
    setAccessToken("expired");
    let calls = 0;
    server.use(
      http.post(`${BASE}/auth/refresh`, () => {
        calls += 1;
        return calls === 1
          ? HttpResponse.json({ error: { code: "refresh_invalid", message: "rotated" } }, { status: 401 })
          : HttpResponse.json({ access_token: "new-token", token_type: "bearer", user: {}, permissions: [] });
      }),
      needsNewToken,
    );

    await expect(apiRequest("/things")).resolves.toEqual({ ok: true });
    expect(calls).toBe(2);
  });

  it("reports the original 401 when the refresh fails", async () => {
    setAccessToken("expired");
    server.use(
      http.post(`${BASE}/auth/refresh`, () =>
        HttpResponse.json({ error: { code: "refresh_invalid", message: "no" } }, { status: 401 }),
      ),
      needsNewToken,
    );

    await expect(apiRequest("/things")).rejects.toMatchObject({ status: 401, code: "invalid_token" });
    await expect(apiRequest("/things")).rejects.toBeInstanceOf(ApiError);
  });

  it("does not try to refresh when the auth endpoints themselves return 401", async () => {
    const refreshes = { n: 0 };
    server.use(
      refreshOk(refreshes),
      http.post(`${BASE}/auth/login`, () =>
        HttpResponse.json({ error: { code: "invalid_credentials", message: "bad" } }, { status: 401 }),
      ),
    );

    await expect(apiRequest("/auth/login", { method: "POST", body: "{}" })).rejects.toMatchObject({
      code: "invalid_credentials",
    });
    expect(refreshes.n).toBe(0);
  });
});
