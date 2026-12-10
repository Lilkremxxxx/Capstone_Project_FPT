import { FormEvent, useEffect, useRef, useState } from "react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { isCancelled, passkeysApi } from "@/modules/auth/passkeys";
import { ApiError, refreshSession } from "@/shared/api/http";

const isReauthRequired = (err: unknown) => err instanceof ApiError && err.code === "reauth_required";

export type Proof = { password?: string; passkey?: { state: string; credential: unknown } };

type Waiter = { resolve: (proof: Proof) => void; reject: (reason: unknown) => void };

/**
 * Adding or removing a passkey and starting 2FA need a fresh sign-in. `run` calls the API; when the server answers
 * `reauth_required` it shows `prompt` (password, or a passkey check when the account has one) and retries once.
 */
export function useReauth(hasPasskey = false, relogin?: () => void) {
  const [open, setOpen] = useState(false);
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const waiter = useRef<Waiter | null>(null);

  const cancelled = () => new Error("reauth_cancelled");

  const ask = () =>
    new Promise<Proof>((resolve, reject) => {
      waiter.current?.reject(cancelled()); // a second request replaces the first prompt
      waiter.current = { resolve, reject };
      setOpen(true);
    });

  useEffect(() => () => waiter.current?.reject(cancelled()), []);

  const settle = (proof: Proof | null) => {
    const current = waiter.current;
    waiter.current = null;
    setOpen(false);
    setPassword("");
    setError(null);
    if (proof) current?.resolve(proof);
    else current?.reject(cancelled());
  };

  const run = async <T,>(call: (proof?: Proof) => Promise<T>): Promise<T> => {
    try {
      return await call();
    } catch (err) {
      if (!isReauthRequired(err)) throw err;
      // This tab may hold a token from a session another tab already rotated: renew once before bothering the user.
      try {
        await refreshSession();
        return await call();
      } catch (again) {
        // a rate-limited refresh or a second reauth_required just means: ask the user
        if (!isReauthRequired(again) && !(again instanceof ApiError && again.status === 429)) throw again;
      }
      return call(await ask());
    }
  };

  const withPasskey = async () => {
    try {
      settle({ passkey: await passkeysApi.reauth() });
    } catch (err) {
      if (!isCancelled(err)) setError("Không xác nhận được bằng passkey.");
    }
  };

  const submit = (event: FormEvent) => {
    event.preventDefault();
    settle({ password });
  };

  const prompt = open ? (
    <form onSubmit={submit} className="surface space-y-3 p-4" aria-label="Xác nhận lại danh tính">
      <p className="font-medium">Xác nhận lại để tiếp tục</p>
      <div className="space-y-2">
        <Label htmlFor="reauth-pw">Mật khẩu hiện tại</Label>
        <Input
          id="reauth-pw"
          type="password"
          required
          autoFocus
          autoComplete="current-password"
          className="h-11 rounded-xl"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />
      </div>
      {error ? (
        <p role="alert" className="rounded-xl bg-destructive/10 px-3 py-2 text-sm text-destructive">
          {error}
        </p>
      ) : null}
      <div className="flex flex-wrap gap-2">
        <Button type="submit" className="h-11 rounded-xl">
          Xác nhận
        </Button>
        {hasPasskey ? (
          <Button type="button" variant="outline" className="h-11 rounded-xl" onClick={() => void withPasskey()}>
            Dùng passkey
          </Button>
        ) : null}
        {relogin ? (
          <Button type="button" variant="outline" className="h-11 rounded-xl" onClick={relogin}>
            Đăng nhập lại
          </Button>
        ) : null}
        <Button type="button" variant="ghost" className="h-11 rounded-xl" onClick={() => settle(null)}>
          Huỷ
        </Button>
      </div>
    </form>
  ) : null;

  return { run, prompt };
}

/** The user dismissed the re-auth prompt: not worth an error banner. */
export const isReauthCancelled = (err: unknown) => err instanceof Error && err.message === "reauth_cancelled";
