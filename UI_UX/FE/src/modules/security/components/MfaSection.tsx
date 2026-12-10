import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Copy, Download, ShieldCheck, ShieldOff } from "lucide-react";
import { FormEvent, useState } from "react";
import { useNavigate } from "react-router-dom";

import { useAuth } from "@/app/providers/AuthProvider";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { authApi } from "@/modules/auth/api";
import { authErrorMessage } from "@/modules/auth/authMessages";
import { passkeysApi } from "@/modules/auth/passkeys";
import { isReauthCancelled, useReauth } from "@/modules/security/useReauth";
import type { MfaSetup } from "@/shared/types/api";

const qrSource = (svg: string) => `data:image/svg+xml;utf8,${encodeURIComponent(svg)}`;

function ErrorText({ message }: { message: string | null }) {
  return message ? (
    <p role="alert" className="rounded-xl bg-destructive/10 px-3 py-2 text-sm text-destructive">
      {message}
    </p>
  ) : null;
}

function RecoveryCodes({ codes, onDone }: { codes: string[]; onDone: () => void }) {
  const [saved, setSaved] = useState(false);
  const text = codes.join("\n");
  const download = () => {
    const url = URL.createObjectURL(new Blob([`FinSTAR Console - mã khôi phục\n\n${text}\n`], { type: "text/plain" }));
    const link = document.createElement("a");
    link.href = url;
    link.download = "finstar-recovery-codes.txt";
    link.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-4">
      <div>
        <h3 className="font-semibold">Lưu mã khôi phục ngay bây giờ</h3>
        <p className="text-sm text-muted-foreground">
          Mỗi mã dùng được một lần khi bạn mất điện thoại. Chúng chỉ hiển thị lúc này và sẽ không xem lại được.
        </p>
      </div>
      <ul className="surface grid grid-cols-2 gap-2 p-4 font-mono text-sm">
        {codes.map((code) => (
          <li key={code}>{code}</li>
        ))}
      </ul>
      <div className="flex flex-wrap gap-2">
        <Button variant="outline" className="h-11 rounded-xl" onClick={() => void navigator.clipboard?.writeText(text)}>
          <Copy aria-hidden /> Sao chép
        </Button>
        <Button variant="outline" className="h-11 rounded-xl" onClick={download}>
          <Download aria-hidden /> Tải xuống
        </Button>
      </div>
      <label className="flex min-h-11 items-center gap-3 text-sm">
        <input type="checkbox" className="size-5" checked={saved} onChange={(e) => setSaved(e.target.checked)} />
        Tôi đã lưu các mã này ở nơi an toàn
      </label>
      <Button className="h-11 w-full rounded-xl" disabled={!saved} onClick={onDone}>
        Hoàn tất
      </Button>
    </div>
  );
}

export function MfaSection() {
  const { markMfaDone, logout, mfaSetupRequired } = useAuth();
  const queryClient = useQueryClient();
  const navigate = useNavigate();
  const status = useQuery({ queryKey: ["mfa", "status"], queryFn: authApi.mfaStatus });
  const [setup, setSetup] = useState<MfaSetup | null>(null);
  const [codes, setCodes] = useState<string[] | null>(null);
  const [mode, setMode] = useState<"regen" | "disable" | null>(null);
  const [code, setCode] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);

  const passkeys = useQuery({ queryKey: ["passkeys"], queryFn: passkeysApi.list });
  const reauth = useReauth(Boolean(passkeys.data?.length), () => void logout());
  const fail = (err: unknown) => setError(isReauthCancelled(err) ? null : authErrorMessage(err, "Có lỗi xảy ra."));
  const reset = () => {
    setCode("");
    setPassword("");
    setMode(null);
    setError(null);
  };

  const start = useMutation({
    mutationFn: () => reauth.run((proof) => authApi.mfaSetup(proof)),
    onSuccess: (data) => {
      setError(null);
      setSetup(data);
    },
    onError: fail,
  });
  const enable = useMutation({
    mutationFn: () => reauth.run((proof) => authApi.mfaEnable(code, proof)),
    onSuccess: (data) => {
      setSetup(null);
      setCodes(data.recovery_codes);
      reset();
    },
    onError: fail,
  });
  const regen = useMutation({
    mutationFn: () => authApi.mfaRecoveryCodes(code),
    onSuccess: (data) => {
      setCodes(data.recovery_codes);
      reset();
      void queryClient.invalidateQueries({ queryKey: ["mfa"] });
    },
    onError: fail,
  });
  const disable = useMutation({
    mutationFn: () => authApi.mfaDisable({ password, code }),
    onSuccess: () => void logout(), // every session was ended by the server
    onError: fail,
  });

  const finish = async () => {
    setCodes(null);
    await markMfaDone();
    await queryClient.invalidateQueries({ queryKey: ["mfa"] });
    if (mfaSetupRequired) navigate("/app", { replace: true });
  };

  const submit = (event: FormEvent, action: () => void) => {
    event.preventDefault();
    setError(null);
    action();
  };

  if (codes) return <RecoveryCodes codes={codes} onDone={() => void finish()} />;

  if (setup) {
    return (
      <form onSubmit={(e) => submit(e, () => enable.mutate())} className="space-y-4">
        <h3 className="font-semibold">Quét mã QR bằng ứng dụng Authenticator</h3>
        <div className="flex flex-col items-center gap-3 sm:flex-row sm:items-start">
          <img
            src={qrSource(setup.qr_svg)}
            alt="Mã QR để thêm tài khoản vào ứng dụng Authenticator"
            className="size-48 rounded-xl bg-white p-2"
          />
          <div className="min-w-0 space-y-2 text-sm">
            <p className="text-muted-foreground">
              Dùng Google Authenticator, Microsoft Authenticator, 1Password hoặc ứng dụng tương tự. Nếu không quét được, nhập
              khoá này:
            </p>
            <p className="break-all rounded-lg bg-foreground/10 px-3 py-2 font-mono text-xs">{setup.secret}</p>
          </div>
        </div>
        <div className="space-y-2">
          <Label htmlFor="enable-code">Nhập mã 6 số hiện trong ứng dụng</Label>
          <Input
            id="enable-code"
            required
            autoFocus
            inputMode="numeric"
            autoComplete="one-time-code"
            maxLength={7}
            className="h-12 rounded-xl text-center font-mono text-lg tracking-widest"
            value={code}
            onChange={(e) => setCode(e.target.value)}
          />
        </div>
        {reauth.prompt}
        <ErrorText message={error} />
        <div className="flex gap-2">
          <Button type="submit" className="h-11 flex-1 rounded-xl" disabled={enable.isPending}>
            Bật xác thực 2 bước
          </Button>
          <Button
            type="button"
            variant="ghost"
            className="h-11 rounded-xl"
            onClick={() => {
              setSetup(null);
              reset();
            }}
          >
            Huỷ
          </Button>
        </div>
      </form>
    );
  }

  const s = status.data;
  if (!s) return <div className="surface h-28 animate-pulse" aria-hidden />;

  if (!s.enabled) {
    return (
      <div className="space-y-4">
        <div className="flex items-start gap-3">
          <ShieldOff className="mt-0.5 size-6 shrink-0 text-warning" aria-hidden />
          <div>
            <h3 className="font-semibold">Xác thực 2 bước đang tắt</h3>
            <p className="text-sm text-muted-foreground">
              {s.setup_required
                ? "Tài khoản quản trị bắt buộc bật xác thực 2 bước trước khi dùng khu vực quản trị và hệ thống."
                : "Thêm một lớp bảo vệ: ngoài mật khẩu, bạn cần mã từ điện thoại mỗi lần đăng nhập."}
            </p>
          </div>
        </div>
        {reauth.prompt}
        <ErrorText message={error} />
        <Button className="h-11 rounded-xl" onClick={() => start.mutate()} disabled={start.isPending}>
          Bắt đầu thiết lập
        </Button>
      </div>
    );
  }

  return (
    <div className="space-y-5">
      <div className="flex items-start gap-3">
        <ShieldCheck className="mt-0.5 size-6 shrink-0 text-success" aria-hidden />
        <div>
          <h3 className="font-semibold">Xác thực 2 bước đang bật</h3>
          <p className="text-sm text-muted-foreground">
            Từ {s.enabled_at ? new Date(s.enabled_at).toLocaleDateString("vi-VN") : "–"} · còn {s.recovery_codes_left} mã khôi phục
            {s.recovery_codes_left <= 2 ? " (nên tạo lại)" : ""}
          </p>
        </div>
      </div>

      {mode ? (
        <form
          onSubmit={(e) => submit(e, () => (mode === "regen" ? regen.mutate() : disable.mutate()))}
          className="surface space-y-3 p-4"
        >
          <p className="font-medium">{mode === "regen" ? "Tạo lại mã khôi phục" : "Tắt xác thực 2 bước"}</p>
          {mode === "disable" ? (
            <div className="space-y-2">
              <Label htmlFor="mfa-pw">Mật khẩu</Label>
              <Input
                id="mfa-pw"
                type="password"
                required
                autoComplete="current-password"
                className="h-11 rounded-xl"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />
            </div>
          ) : null}
          <div className="space-y-2">
            <Label htmlFor="mfa-code2">Mã 6 số hiện tại</Label>
            <Input
              id="mfa-code2"
              required
              inputMode="numeric"
              autoComplete="one-time-code"
              maxLength={7}
              className="h-11 rounded-xl font-mono tracking-widest"
              value={code}
              onChange={(e) => setCode(e.target.value)}
            />
          </div>
          <ErrorText message={error} />
          <div className="flex gap-2">
            <Button
              type="submit"
              variant={mode === "disable" ? "destructive" : "default"}
              className="h-11 flex-1 rounded-xl"
              disabled={regen.isPending || disable.isPending}
            >
              {mode === "regen" ? "Tạo mã mới" : "Tắt và đăng xuất mọi thiết bị"}
            </Button>
            <Button type="button" variant="ghost" className="h-11 rounded-xl" onClick={reset}>
              Huỷ
            </Button>
          </div>
        </form>
      ) : (
        <div className="flex flex-wrap gap-2">
          <Button variant="outline" className="h-11 rounded-xl" onClick={() => setMode("regen")}>
            Tạo lại mã khôi phục
          </Button>
          <Button variant="outline" className="h-11 rounded-xl" onClick={() => setMode("disable")}>
            Tắt xác thực 2 bước
          </Button>
        </div>
      )}
    </div>
  );
}
