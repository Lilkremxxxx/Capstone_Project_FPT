import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Fingerprint, Trash2 } from "lucide-react";
import { FormEvent, useState } from "react";

import { useAuth } from "@/app/providers/AuthProvider";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { authApi } from "@/modules/auth/api";
import { authErrorMessage } from "@/modules/auth/authMessages";
import { isCancelled, passkeysApi } from "@/modules/auth/passkeys";
import { relativeTime } from "@/lib/utils";
import { isReauthCancelled, useReauth } from "@/modules/security/useReauth";

/** Passkeys: sign in with this device's PIN / fingerprint / face. Each one also counts as two-factor. */
export function PasskeySection() {
  const queryClient = useQueryClient();
  const { markMfaDone, logout } = useAuth();
  const [name, setName] = useState("");
  const [code, setCode] = useState("");
  const [error, setError] = useState<string | null>(null);
  const list = useQuery({ queryKey: ["passkeys"], queryFn: passkeysApi.list });
  const mfa = useQuery({ queryKey: ["mfa", "status"], queryFn: authApi.mfaStatus });
  const needsCode = Boolean(mfa.data?.enabled);
  const reauth = useReauth(Boolean(list.data?.length), () => void logout());

  const changed = async () => {
    setError(null);
    await queryClient.invalidateQueries({ queryKey: ["passkeys"] });
    await markMfaDone(); // a first passkey satisfies the admin 2FA rule; removing the last one may undo that
  };
  const add = useMutation({
    mutationFn: async () => {
      const typed = code.trim();
      const second = needsCode ? (/^\d{6}$/.test(typed) ? { code: typed } : { recovery_code: typed }) : {};
      const prepared = await reauth.run((proof) => passkeysApi.prepare(proof));
      return passkeysApi.register(prepared, name.trim() || "Passkey", second);
    },
    onSuccess: async () => {
      setName("");
      setCode("");
      await changed();
    },
    onError: (err) => setError(isCancelled(err) || isReauthCancelled(err) ? null : authErrorMessage(err, "Không thêm được passkey.")),
  });
  const remove = useMutation({
    mutationFn: (id: string) => reauth.run((proof) => passkeysApi.remove(id, proof)),
    onSuccess: changed,
    onError: (err) => setError(isReauthCancelled(err) ? null : authErrorMessage(err, "Không xoá được passkey.")),
  });

  if (!passkeysApi.supported()) {
    return <p className="text-sm text-muted-foreground">Trình duyệt này không hỗ trợ passkey.</p>;
  }

  const submit = (event: FormEvent) => {
    event.preventDefault();
    add.mutate();
  };

  return (
    <div className="space-y-4">
      <p className="text-sm text-muted-foreground">
        Đăng nhập bằng mã PIN, vân tay hoặc khuôn mặt của thiết bị thay cho email và mật khẩu. Passkey cũng được tính là xác thực 2
        bước. Khi tài khoản có passkey mà chưa bật TOTP, đăng nhập bằng mật khẩu hoặc Google sẽ yêu cầu dùng passkey.
      </p>

      {list.data?.length ? (
        <ul className="space-y-2">
          {list.data.map((p) => (
            <li key={p.id} className="flex items-center gap-3 rounded-xl border border-foreground/10 p-3">
              <Fingerprint className="size-5 shrink-0 text-muted-foreground" aria-hidden />
              <span className="min-w-0 flex-1">
                <span className="block truncate font-medium">{p.name}</span>
                <span className="block text-xs text-muted-foreground">
                  Thêm {relativeTime(p.created_at)} · dùng lần cuối {p.last_used_at ? relativeTime(p.last_used_at) : "chưa dùng"}
                </span>
              </span>
              <Button
                variant="ghost"
                size="icon"
                className="size-11 rounded-xl text-destructive"
                aria-label={`Xoá passkey ${p.name}`}
                disabled={remove.isPending}
                onClick={() => {
                  if (window.confirm(`Xoá passkey "${p.name}"? Thiết bị đó sẽ không đăng nhập được nữa.`)) remove.mutate(p.id);
                }}
              >
                <Trash2 aria-hidden />
              </Button>
            </li>
          ))}
        </ul>
      ) : list.data ? (
        <p className="text-sm text-muted-foreground">Chưa có passkey nào.</p>
      ) : null}

      {reauth.prompt}

      <form onSubmit={submit} className="space-y-3">
        <div className="space-y-1.5">
          <Label htmlFor="passkey-name">Tên thiết bị</Label>
          <Input
            id="passkey-name"
            className="h-11 rounded-xl"
            placeholder="Ví dụ: Laptop Windows"
            maxLength={60}
            value={name}
            onChange={(e) => setName(e.target.value)}
          />
        </div>
        {needsCode ? (
          <div className="space-y-1.5">
            <Label htmlFor="passkey-code">Mã 2FA hiện tại hoặc mã khôi phục</Label>
            <Input
              id="passkey-code"
              className="h-11 rounded-xl"
              autoComplete="one-time-code"
              required
              value={code}
              onChange={(e) => setCode(e.target.value)}
            />
          </div>
        ) : null}
        {error ? (
          <p role="alert" className="rounded-xl bg-destructive/10 px-3 py-2 text-sm text-destructive">
            {error}
          </p>
        ) : null}
        <Button type="submit" className="h-11 gap-2 rounded-xl" disabled={add.isPending}>
          <Fingerprint aria-hidden /> {add.isPending ? "Đang chờ thiết bị…" : "Thêm passkey"}
        </Button>
      </form>
    </div>
  );
}
