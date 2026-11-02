import { motion } from "framer-motion";
import { Laptop, Moon, Sun, type LucideIcon } from "lucide-react";
import { useState, type ReactNode } from "react";

import { usePreferences } from "@/app/providers/PreferencesProvider";
import { ChangePasswordForm } from "@/app/shell/ChangePasswordForm";
import { Button } from "@/components/ui/button";
import { Slider } from "@/components/ui/slider";
import { Switch } from "@/components/ui/switch";
import { spring } from "@/design/motion";
import { alphaToTransparency, BLUR_MAX, BLUR_MIN, transparencyToAlpha, type Theme } from "@/design/prefs";
import { cn } from "@/lib/utils";

const THEMES: { value: Theme; label: string; icon: LucideIcon }[] = [
  { value: "light", label: "Sáng", icon: Sun },
  { value: "dark", label: "Tối", icon: Moon },
  { value: "system", label: "Tự động", icon: Laptop },
];

function Row({ label, value, children }: { label: string; value: string; children: ReactNode }) {
  return (
    <div className="space-y-1">
      <div className="flex items-baseline justify-between">
        <span className="font-medium">{label}</span>
        <span className="font-mono text-xs text-muted-foreground">{value}</span>
      </div>
      {children}
    </div>
  );
}

function ToggleRow({
  label,
  hint,
  checked,
  onChange,
}: {
  label: string;
  hint: string;
  checked: boolean;
  onChange: (value: boolean) => void;
}) {
  return (
    <label className="flex min-h-11 cursor-pointer items-center justify-between gap-4">
      <span>
        <span className="block font-medium">{label}</span>
        <span className="block text-xs text-muted-foreground">{hint}</span>
      </span>
      <Switch checked={checked} onCheckedChange={onChange} />
    </label>
  );
}

export function SettingsPanel() {
  const { prefs, update, reset } = usePreferences();
  const transparency = alphaToTransparency(prefs.glass_alpha);
  const [showPassword, setShowPassword] = useState(false);

  return (
    <div className="space-y-5 p-5 text-sm">
      <div>
        <h2 className="text-base font-semibold">Giao diện</h2>
        <p className="text-muted-foreground">Lưu theo tài khoản của bạn.</p>
      </div>

      <Row label="Độ trong suốt" value={`${transparency}%`}>
        <Slider
          aria-label="Độ trong suốt"
          min={0}
          max={100}
          step={1}
          value={[transparency]}
          onValueChange={([v]) => update({ glass_alpha: transparencyToAlpha(v) })}
        />
      </Row>

      <Row label="Độ mờ nền" value={`${prefs.glass_blur}px`}>
        <Slider
          aria-label="Độ mờ nền"
          min={BLUR_MIN}
          max={BLUR_MAX}
          step={1}
          value={[prefs.glass_blur]}
          onValueChange={([v]) => update({ glass_blur: v })}
        />
      </Row>

      <div role="radiogroup" aria-label="Chế độ màu" className="grid grid-cols-3 gap-1 rounded-2xl bg-muted p-1">
        {THEMES.map(({ value, label, icon: Icon }) => {
          const active = prefs.theme === value;
          return (
            <button
              key={value}
              type="button"
              role="radio"
              aria-checked={active}
              onClick={() => update({ theme: value })}
              className={cn(
                "relative flex h-10 items-center justify-center gap-1.5 rounded-xl text-sm font-medium",
                active ? "text-foreground" : "text-muted-foreground",
              )}
            >
              {active && (
                <motion.span
                  layoutId="theme-pill"
                  transition={spring.snappy}
                  className="absolute inset-0 rounded-xl bg-background shadow-sm"
                />
              )}
              <Icon className="relative size-4" aria-hidden />
              <span className="relative">{label}</span>
            </button>
          );
        })}
      </div>

      <div className="space-y-1">
        <ToggleRow
          label="Nền chuyển động"
          hint="Tắt để tiết kiệm pin"
          checked={prefs.animated_bg}
          onChange={(v) => update({ animated_bg: v })}
        />
        <ToggleRow
          label="Giảm chuyển động"
          hint="Hạn chế hiệu ứng trượt, nảy"
          checked={prefs.reduce_motion}
          onChange={(v) => update({ reduce_motion: v })}
        />
        <ToggleRow
          label="Giảm trong suốt"
          hint="Nền đặc, dễ đọc hơn"
          checked={prefs.reduce_transparency}
          onChange={(v) => update({ reduce_transparency: v })}
        />
      </div>

      <Button variant="ghost" className="w-full" onClick={reset}>
        Đặt lại mặc định
      </Button>

      <div className="border-t border-border pt-4">
        {showPassword ? (
          <ChangePasswordForm />
        ) : (
          <Button variant="outline" className="h-11 w-full rounded-xl" onClick={() => setShowPassword(true)}>
            Đổi mật khẩu
          </Button>
        )}
      </div>
    </div>
  );
}
