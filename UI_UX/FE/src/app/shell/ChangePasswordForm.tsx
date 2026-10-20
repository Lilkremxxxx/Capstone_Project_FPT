import { FormEvent, useState } from "react";

import { useAuth } from "@/app/providers/AuthProvider";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { authApi } from "@/modules/auth/api";
import { authErrorMessage } from "@/modules/auth/authMessages";

/** Changing the password signs every device out, so on success we sign out here too. */
export function ChangePasswordForm() {
  const { logout } = useAuth();
  const [current, setCurrent] = useState("");
  const [next, setNext] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const onSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await authApi.changePassword({ current_password: current, new_password: next });
      await logout();
    } catch (err) {
      setError(authErrorMessage(err, "Không đổi được mật khẩu."));
      setBusy(false);
    }
  };

  return (
    <form onSubmit={onSubmit} className="space-y-3">
      <div className="space-y-2">
        <Label htmlFor="pw-current">Mật khẩu hiện tại</Label>
        <Input
          id="pw-current"
          type="password"
          autoComplete="current-password"
          required
          className="h-11 rounded-xl"
          value={current}
          onChange={(e) => setCurrent(e.target.value)}
        />
      </div>
      <div className="space-y-2">
        <Label htmlFor="pw-new">Mật khẩu mới</Label>
        <Input
          id="pw-new"
          type="password"
          autoComplete="new-password"
          required
          minLength={12}
          maxLength={128}
          className="h-11 rounded-xl"
          value={next}
          onChange={(e) => setNext(e.target.value)}
        />
        <p className="text-xs text-muted-foreground">Tối thiểu 12 ký tự. Bạn sẽ phải đăng nhập lại trên mọi thiết bị.</p>
      </div>
      {error ? (
        <p role="alert" className="rounded-xl bg-destructive/10 px-3 py-2 text-sm text-destructive">
          {error}
        </p>
      ) : null}
      <Button type="submit" className="h-11 w-full rounded-xl" disabled={busy}>
        {busy ? "Đang đổi…" : "Đổi mật khẩu"}
      </Button>
    </form>
  );
}
