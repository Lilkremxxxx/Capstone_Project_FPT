import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Trash2 } from "lucide-react";
import { FormEvent, useState } from "react";

import { useAuth } from "@/app/providers/AuthProvider";
import { Button } from "@/components/ui/button";
import { DatePicker, toIso } from "@/components/ui/date-picker";
import { SimpleSelect } from "@/components/ui/select";
import { Drawer, DrawerContent, DrawerDescription, DrawerTitle } from "@/components/ui/drawer";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Switch } from "@/components/ui/switch";
import { adminApi } from "@/modules/admin/api";
import { errorText } from "@/modules/admin/components/UsersTab";
import { ACCESS_LABEL, RESOURCE_LABEL, RESOURCE_PLACEHOLDER } from "@/modules/admin/labels";
import type { AccessLevel, AdminUser, ResourceType } from "@/shared/types/api";

const TYPE_OPTIONS = (Object.keys(RESOURCE_LABEL) as ResourceType[]).map((t) => ({ value: t, label: RESOURCE_LABEL[t] }));
const ACCESS_OPTIONS = (Object.keys(ACCESS_LABEL) as AccessLevel[]).map((a) => ({ value: a, label: ACCESS_LABEL[a] }));
const dateText = (iso: string | null) => (iso ? new Date(iso).toLocaleDateString("vi-VN") : "Không giới hạn");

type Props = { user: AdminUser | null; onClose: () => void };

export function GrantsSheet({ user, onClose }: Props) {
  const { user: me } = useAuth();
  const isOwner = Boolean(me?.is_superuser);
  const queryClient = useQueryClient();
  const [type, setType] = useState<ResourceType>("folder");
  const [ref, setRef] = useState("");
  const [access, setAccess] = useState<AccessLevel>("read");
  const [destructive, setDestructive] = useState(false);
  const [expires, setExpires] = useState("");
  const [confirmId, setConfirmId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const grantsQuery = useQuery({
    queryKey: ["admin", "grants", user?.id],
    queryFn: () => adminApi.grants(user!.id),
    enabled: Boolean(user),
  });
  const refresh = () => {
    setError(null);
    void queryClient.invalidateQueries({ queryKey: ["admin"] });
  };
  const create = useMutation({
    mutationFn: () =>
      adminApi.createGrant(user!.id, {
        resource_type: type,
        resource_ref: ref,
        access,
        allow_destructive: destructive,
        expires_at: expires ? new Date(`${expires}T23:59:59`).toISOString() : null,
      }),
    onSuccess: () => {
      setRef("");
      setDestructive(false);
      setExpires("");
      refresh();
    },
    onError: (err) => setError(errorText(err)),
  });
  const toggle = useMutation({
    mutationFn: ({ id, value }: { id: string; value: boolean }) => adminApi.patchGrant(id, { allow_destructive: value }),
    onSuccess: refresh,
    onError: (err) => setError(errorText(err)),
  });
  const remove = useMutation({
    mutationFn: (id: string) => adminApi.removeGrant(id),
    onSuccess: () => {
      setConfirmId(null);
      refresh();
    },
    onError: (err) => setError(errorText(err)),
  });

  const submit = (event: FormEvent) => {
    event.preventDefault();
    create.mutate();
  };

  return (
    <Drawer open={Boolean(user)} onOpenChange={(open) => !open && onClose()}>
      <DrawerContent className="h-[88dvh] md:mx-auto md:max-w-2xl">
        <div className="min-h-0 flex-1 space-y-5 overflow-y-auto p-5">
          <div>
            <DrawerTitle className="text-lg font-semibold">Quyền của {user?.full_name}</DrawerTitle>
            <DrawerDescription className="text-sm text-muted-foreground">
              {user?.email}. Mặc định không có quyền nào; chỉ những mục dưới đây được phép.
            </DrawerDescription>
          </div>

          {error ? (
            <p role="alert" className="rounded-xl bg-destructive/10 px-3 py-2 text-sm text-destructive">
              {error}
            </p>
          ) : null}

          <ul className="space-y-2">
            {grantsQuery.data?.length === 0 ? (
              <li className="surface p-4 text-center text-sm text-muted-foreground">Chưa có quyền nào.</li>
            ) : null}
            {grantsQuery.data?.map((g) => (
              <li key={g.id} className="surface space-y-3 p-4">
                <div className="flex items-start justify-between gap-3">
                  <div className="min-w-0">
                    <p className="text-xs text-muted-foreground">{RESOURCE_LABEL[g.resource_type]}</p>
                    <p className="break-all font-mono text-sm">{g.resource_ref}</p>
                    <p className="mt-1 text-xs text-muted-foreground">
                      {ACCESS_LABEL[g.access]} · hết hạn: {dateText(g.expires_at)}
                    </p>
                  </div>
                  {confirmId === g.id ? (
                    <div className="flex shrink-0 gap-2">
                      <Button variant="destructive" className="h-11 rounded-xl" disabled={remove.isPending} onClick={() => remove.mutate(g.id)}>
                        Thu hồi
                      </Button>
                      <Button variant="ghost" className="h-11 rounded-xl" onClick={() => setConfirmId(null)}>
                        Huỷ
                      </Button>
                    </div>
                  ) : (
                    <Button variant="ghost" size="icon" className="size-11 shrink-0 rounded-xl" aria-label="Thu hồi quyền" onClick={() => setConfirmId(g.id)}>
                      <Trash2 aria-hidden />
                    </Button>
                  )}
                </div>
                <label className="flex min-h-11 items-center justify-between gap-4 text-sm">
                  <span>
                    <span className="block font-medium">Cho phép xoá (file, thư mục, bảng, database)</span>
                    <span className="block text-xs text-muted-foreground">
                      {isOwner ? "Mọi thao tác xoá vẫn phải xác nhận trước khi chạy." : "Chỉ owner mới bật được."}
                    </span>
                  </span>
                  <Switch
                    checked={g.allow_destructive}
                    disabled={!isOwner || toggle.isPending}
                    onCheckedChange={(value) => toggle.mutate({ id: g.id, value })}
                    aria-label="Cho phép xoá"
                  />
                </label>
              </li>
            ))}
          </ul>

          <form onSubmit={submit} className="surface space-y-4 p-4">
            <p className="font-medium">Cấp quyền mới</p>
            <div className="grid gap-4 sm:grid-cols-2">
              <div className="space-y-2">
                <Label htmlFor="grant-type">Loại</Label>
                <SimpleSelect id="grant-type" value={type} onChange={setType} options={TYPE_OPTIONS} />
              </div>
              <div className="space-y-2">
                <Label htmlFor="grant-access">Mức truy cập</Label>
                <SimpleSelect id="grant-access" value={access} onChange={setAccess} options={ACCESS_OPTIONS} />
              </div>
            </div>
            <div className="space-y-2">
              <Label htmlFor="grant-ref">{type === "folder" ? "Đường dẫn tuyệt đối" : "Tên"}</Label>
              <Input
                id="grant-ref"
                required
                className="h-11 rounded-xl font-mono"
                placeholder={RESOURCE_PLACEHOLDER[type]}
                value={ref}
                onChange={(e) => setRef(e.target.value)}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="grant-exp">Hết hạn (tuỳ chọn)</Label>
              <DatePicker id="grant-exp" value={expires} min={toIso(new Date())} onChange={setExpires} placeholder="Không hết hạn" />
            </div>
            <label className="flex min-h-11 items-center justify-between gap-4 text-sm">
              <span className="font-medium">Cho phép xoá</span>
              <Switch checked={destructive} disabled={!isOwner} onCheckedChange={setDestructive} aria-label="Cho phép xoá" />
            </label>
            <Button type="submit" className="h-11 w-full rounded-xl" disabled={create.isPending}>
              {create.isPending ? "Đang cấp…" : "Cấp quyền"}
            </Button>
          </form>
        </div>
      </DrawerContent>
    </Drawer>
  );
}
