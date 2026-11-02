import { FormEvent, useState } from "react";
import { Link } from "react-router-dom";

import { useAuth } from "@/app/providers/AuthProvider";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { authErrorMessage } from "@/modules/auth/authMessages";
import { AuthLayout } from "@/modules/auth/components/AuthLayout";

export function RegisterPage() {
  const { register } = useAuth();
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [done, setDone] = useState(false);

  const onSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setLoading(true);
    setError(null);
    try {
      await register({ full_name: fullName, email, password });
      setDone(true);
    } catch (err) {
      setError(authErrorMessage(err, "Không thể tạo tài khoản. Vui lòng thử lại."));
    } finally {
      setLoading(false);
    }
  };

  const login = (
    <Link className="font-medium text-primary underline-offset-4 hover:underline" to="/login">
      Đăng nhập
    </Link>
  );

  if (done) {
    return (
      <AuthLayout
        title="Đã gửi yêu cầu"
        subtitle="Quản trị viên sẽ duyệt tài khoản của bạn. Sau khi được duyệt, bạn có thể đăng nhập."
        footer={login}
      >
        <p role="status" className="surface p-4 text-sm">
          Tài khoản <strong>{email}</strong> đang chờ duyệt.
        </p>
      </AuthLayout>
    );
  }

  return (
    <AuthLayout
      title="Xin quyền truy cập"
      subtitle="Trang này chỉ dành cho thành viên dự án."
      footer={<>Đã có tài khoản? {login}</>}
    >
      <form onSubmit={onSubmit} className="space-y-4">
        <div className="space-y-2">
          <Label htmlFor="full-name">Họ và tên</Label>
          <Input
            id="full-name"
            autoComplete="name"
            required
            maxLength={120}
            className="h-11 rounded-xl"
            value={fullName}
            onChange={(event) => setFullName(event.target.value)}
          />
        </div>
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
            autoComplete="new-password"
            required
            minLength={12}
            maxLength={128}
            aria-describedby="password-hint"
            className="h-11 rounded-xl"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
          />
          <p id="password-hint" className="text-xs text-muted-foreground">
            Tối thiểu 12 ký tự.
          </p>
        </div>
        {error ? (
          <p role="alert" className="rounded-xl bg-destructive/10 px-3 py-2 text-sm text-destructive">
            {error}
          </p>
        ) : null}
        <Button type="submit" className="h-11 w-full rounded-xl" disabled={loading}>
          {loading ? "Đang gửi…" : "Gửi yêu cầu"}
        </Button>
      </form>
    </AuthLayout>
  );
}
