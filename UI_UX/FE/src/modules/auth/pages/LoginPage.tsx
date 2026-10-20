import { Fingerprint } from "lucide-react";
import { FormEvent, useEffect, useState } from "react";
import { Link, Navigate, useNavigate } from "react-router-dom";

import { useAuth } from "@/app/providers/AuthProvider";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { authErrorMessage } from "@/modules/auth/authMessages";
import { isCancelled, passkeysApi } from "@/modules/auth/passkeys";
import { AuthLayout } from "@/modules/auth/components/AuthLayout";
import type { MfaChallenge, MfaMethod } from "@/shared/types/api";

const GOOGLE_ERRORS: Record<string, string> = {
  google_pending: "Tài khoản Google của bạn đã được ghi nhận và đang chờ quản trị viên duyệt.",
  google_disabled: "Tài khoản này đã bị khoá.",
  google_unverified: "Email Google chưa được xác minh.",
  google_not_configured: "Đăng nhập Google chưa được cấu hình.",
  google_failed: "Đăng nhập Google không thành công. Vui lòng thử lại.",
  passkey_required: 'Tài khoản này đăng nhập bằng passkey. Bấm "Đăng nhập bằng passkey".',
};

function GoogleIcon() {
  return (
    <svg viewBox="0 0 48 48" className="size-5" aria-hidden>
      <path
        fill="#EA4335"
        d="M24 9.5c3.5 0 6.6 1.2 9.1 3.6l6.8-6.8C35.8 2.4 30.3 0 24 0 14.6 0 6.5 5.4 2.6 13.2l7.9 6.1C12.4 13.6 17.7 9.5 24 9.5z"
      />
      <path fill="#4285F4" d="M46.5 24.5c0-1.6-.1-3.1-.4-4.5H24v9h12.7c-.6 3-2.2 5.5-4.7 7.2l7.6 5.9c4.4-4.1 6.9-10.2 6.9-17.6z" />
      <path fill="#FBBC05" d="M10.5 28.7c-.5-1.5-.8-3-.8-4.7s.3-3.2.8-4.7l-7.9-6.1C.9 16.4 0 20.1 0 24s.9 7.6 2.6 10.8l7.9-6.1z" />
      <path
        fill="#34A853"
        d="M24 48c6.5 0 11.9-2.1 15.9-5.8l-7.6-5.9c-2.1 1.4-4.9 2.3-8.3 2.3-6.3 0-11.6-4.1-13.5-9.8l-7.9 6.1C6.5 42.6 14.6 48 24 48z"
      />
    </svg>
  );
}

export function LoginPage() {
  const navigate = useNavigate();
  const { ready, user, login, loginWithMfa, loginWithPasskey } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [mfaToken, setMfaToken] = useState<string | null>(null);
  const [useRecovery, setUseRecovery] = useState(false);
  const [mfaMethods, setMfaMethods] = useState<MfaMethod[]>(["totp"]);
  const [mfaMode, setMfaMode] = useState<MfaMethod>("totp");
  const [code, setCode] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  // Back from Google: `?error=` explains a refusal, `#mfa=` carries the second-step token (fragment: never logged).
  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const hash = new URLSearchParams(window.location.hash.slice(1));
    const mfa = hash.get("mfa");
    const failure = params.get("error");
    if (mfa) startSecondStep({ mfa_required: true, mfa_token: mfa, methods: hash.get("methods")?.split(",") as MfaMethod[] | undefined });
    if (failure) setError(GOOGLE_ERRORS[failure] ?? null);
    if (mfa || failure) window.history.replaceState(null, "", window.location.pathname);
  }, []);

  if (ready && user) return <Navigate to="/app" replace />;

  function startSecondStep(challenge: MfaChallenge) {
    const methods = challenge.methods?.length ? challenge.methods : (["totp"] as MfaMethod[]);
    setMfaMethods(methods);
    setMfaMode(methods[0]); // passkey first when the account has one
    setMfaToken(challenge.mfa_token);
  }

  const run = async (action: () => Promise<void>, fallback: string) => {
    setLoading(true);
    setError(null);
    try {
      await action();
    } catch (err) {
      setError(authErrorMessage(err, fallback));
    } finally {
      setLoading(false);
    }
  };

  const onPassword = (event: FormEvent) => {
    event.preventDefault();
    void run(async () => {
      const challenge = await login({ email, password });
      if (challenge) startSecondStep(challenge);
      else navigate("/app");
    }, "Không thể đăng nhập. Vui lòng thử lại.");
  };

  const onPasskey = () =>
    void run(async () => {
      try {
        await loginWithPasskey();
        navigate("/app");
      } catch (err) {
        if (!isCancelled(err)) throw err;
      }
    }, "Đăng nhập bằng passkey không thành công.");

  const onMfaPasskey = () => {
    if (!mfaToken) return;
    void run(async () => {
      try {
        await loginWithMfa({ mfa_token: mfaToken, passkey: await passkeysApi.mfa(mfaToken) });
        navigate("/app");
      } catch (err) {
        if (!isCancelled(err)) throw err;
      }
    }, "Không xác minh được passkey.");
  };

  const onCode = (event: FormEvent) => {
    event.preventDefault();
    if (!mfaToken) return;
    void run(async () => {
      await loginWithMfa(useRecovery ? { mfa_token: mfaToken, recovery_code: code } : { mfa_token: mfaToken, code });
      navigate("/app");
    }, "Mã không hợp lệ.");
  };

  if (mfaToken) {
    return (
      <AuthLayout
        title="Xác thực 2 bước"
        subtitle={
          mfaMode === "passkey"
            ? "Xác nhận bằng passkey: mã PIN, vân tay hoặc khuôn mặt của thiết bị."
            : useRecovery
              ? "Nhập một mã khôi phục chưa dùng."
              : "Nhập mã 6 số từ ứng dụng Authenticator."
        }
        footer={
          <button
            type="button"
            className="font-medium text-primary underline-offset-4 hover:underline"
            onClick={() => {
              setMfaToken(null);
              setCode("");
              setError(null);
              setUseRecovery(false);
            }}
          >
            Quay lại đăng nhập
          </button>
        }
      >
        {mfaMode === "passkey" ? (
          <div className="space-y-4">
            {error ? (
              <p role="alert" className="rounded-xl bg-destructive/10 px-3 py-2 text-sm text-destructive">
                {error}
              </p>
            ) : null}
            <Button type="button" className="h-11 w-full gap-2 rounded-xl" disabled={loading} onClick={onMfaPasskey}>
              <Fingerprint className="size-5" aria-hidden /> {loading ? "Đang chờ thiết bị…" : "Xác nhận bằng passkey"}
            </Button>
            {mfaMethods.includes("totp") ? (
              <button
                type="button"
                className="block w-full text-center text-sm text-muted-foreground underline-offset-4 hover:underline"
                onClick={() => {
                  setMfaMode("totp");
                  setError(null);
                }}
              >
                Dùng mã từ ứng dụng Authenticator
              </button>
            ) : null}
          </div>
        ) : (
          <form onSubmit={onCode} className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="mfa-code">{useRecovery ? "Mã khôi phục" : "Mã xác thực"}</Label>
              <Input
                id="mfa-code"
                autoFocus
                required
                autoComplete="one-time-code"
                inputMode={useRecovery ? "text" : "numeric"}
                maxLength={useRecovery ? 16 : 7}
                className="h-12 rounded-xl text-center font-mono text-lg tracking-widest"
                placeholder={useRecovery ? "xxxxx-xxxxx" : "123456"}
                value={code}
                onChange={(event) => setCode(event.target.value)}
              />
            </div>
            {error ? (
              <p role="alert" className="rounded-xl bg-destructive/10 px-3 py-2 text-sm text-destructive">
                {error}
              </p>
            ) : null}
            <Button type="submit" className="h-11 w-full rounded-xl" disabled={loading}>
              {loading ? "Đang xác thực…" : "Xác nhận"}
            </Button>
            <button
              type="button"
              className="block w-full text-center text-sm text-muted-foreground underline-offset-4 hover:underline"
              onClick={() => {
                setUseRecovery(!useRecovery);
                setCode("");
                setError(null);
              }}
            >
              {useRecovery ? "Dùng mã từ ứng dụng" : "Mất điện thoại? Dùng mã khôi phục"}
            </button>
          </form>
        )}
        {mfaMode === "totp" && mfaMethods.includes("passkey") ? (
          <button
            type="button"
            className="mt-3 block w-full text-center text-sm text-muted-foreground underline-offset-4 hover:underline"
            onClick={() => {
              setMfaMode("passkey");
              setError(null);
            }}
          >
            Dùng passkey
          </button>
        ) : null}
      </AuthLayout>
    );
  }

  return (
    <AuthLayout
      title="Đăng nhập"
      subtitle="Dùng tài khoản đã được quản trị viên duyệt."
      footer={
        <>
          Chưa có tài khoản?{" "}
          <Link className="font-medium text-primary underline-offset-4 hover:underline" to="/register">
            Xin quyền truy cập
          </Link>
        </>
      }
    >
      <form onSubmit={onPassword} className="space-y-4">
        <div className="space-y-2">
          <Label htmlFor="email">Email</Label>
          <Input
            id="email"
            type="email"
            autoComplete="username"
            required
            className="h-11 rounded-xl"
            value={email}
            onChange={(event) => setEmail(event.target.value)}
          />
        </div>
        <div className="space-y-2">
          <Label htmlFor="password">Mật khẩu</Label>
          <Input
            id="password"
            type="password"
            autoComplete="current-password"
            required
            className="h-11 rounded-xl"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
          />
        </div>
        {error ? (
          <p role="alert" className="rounded-xl bg-destructive/10 px-3 py-2 text-sm text-destructive">
            {error}
          </p>
        ) : null}
        <Button type="submit" className="h-11 w-full rounded-xl" disabled={loading}>
          {loading ? "Đang đăng nhập…" : "Đăng nhập"}
        </Button>
      </form>
      <div className="my-4 flex items-center gap-3 text-xs text-muted-foreground" aria-hidden>
        <span className="h-px flex-1 bg-foreground/15" /> hoặc <span className="h-px flex-1 bg-foreground/15" />
      </div>
      <Button
        type="button"
        variant="outline"
        className="h-11 w-full gap-2 rounded-xl"
        onClick={() => window.location.assign("/api/v1/auth/google/start")}
      >
        <GoogleIcon /> Tiếp tục với Google
      </Button>
      {passkeysApi.supported() ? (
        <Button type="button" variant="outline" className="mt-2 h-11 w-full gap-2 rounded-xl" disabled={loading} onClick={onPasskey}>
          <Fingerprint className="size-5" aria-hidden /> Đăng nhập bằng passkey
        </Button>
      ) : null}
    </AuthLayout>
  );
}
