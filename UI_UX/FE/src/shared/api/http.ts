import { getAccessToken, setAccessToken } from "@/modules/auth/session";
import { env } from "@/shared/config/env";
import type { AuthResponse } from "@/shared/types/api";

type ApiErrorPayload = {
  error?: {
    code?: string;
    message?: string;
    details?: unknown;
    request_id?: string | null;
  };
};

export class ApiError extends Error {
  status: number;
  code?: string;
  details?: unknown;
  requestId?: string | null;

  constructor(message: string, status: number, payload?: ApiErrorPayload) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = payload?.error?.code;
    this.details = payload?.error?.details;
    this.requestId = payload?.error?.request_id;
  }
}

// One refresh at a time: React StrictMode and parallel requests would otherwise rotate the cookie twice.
let refreshing: Promise<AuthResponse> | null = null;

export function refreshSession(): Promise<AuthResponse> {
  refreshing ??= sendRefresh()
    .then((response) => {
      setAccessToken(response.access_token);
      return response;
    })
    .finally(() => {
      refreshing = null;
    });
  return refreshing;
}

// Another tab may have just rotated the cookie this request carried: wait a moment and read the new one.
async function sendRefresh(): Promise<AuthResponse> {
  try {
    return await send<AuthResponse>("/auth/refresh", { method: "POST" }, false);
  } catch (err) {
    if (!(err instanceof ApiError && err.status === 401)) throw err;
    await new Promise((resolve) => setTimeout(resolve, 300));
    return send<AuthResponse>("/auth/refresh", { method: "POST" }, false);
  }
}

export function apiRequest<T>(path: string, init: RequestInit = {}): Promise<T> {
  return send<T>(path, init, true);
}

async function send<T>(path: string, init: RequestInit, canRetry: boolean): Promise<T> {
  const headers = new Headers(init.headers);
  const token = getAccessToken();

  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }
  if (init.body && !(init.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }

  const response = await fetch(`${env.apiBaseUrl}${path}`, {
    ...init,
    headers,
    credentials: "include",
  });

  // The access token lives 15 minutes; renew it once and replay the request.
  if (response.status === 401 && canRetry && !path.startsWith("/auth/")) {
    try {
      await refreshSession();
      return await send<T>(path, init, false);
    } catch {
      // Fall through to report the original failure below.
    }
  }

  if (response.status === 204) {
    return undefined as T;
  }

  const text = await response.text();
  const parsed = text ? (JSON.parse(text) as T | ApiErrorPayload) : undefined;

  if (!response.ok) {
    const payload = parsed as ApiErrorPayload | undefined;
    throw new ApiError(
      payload?.error?.message ?? `HTTP ${response.status}`,
      response.status,
      payload,
    );
  }

  return parsed as T;
}
