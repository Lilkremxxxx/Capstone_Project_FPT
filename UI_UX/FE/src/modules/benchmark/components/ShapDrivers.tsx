import { useCanSeeInternal } from "@/app/providers/internal";
import type { Detail } from "@/modules/benchmark/api";

/** Head 1 dựa vào gì: đóng góp TreeSHAP lấy thẳng từ 25 cây LightGBM (live_benchmark/team/explain_shap.py), không qua LLM. */
export function ShapDrivers({ d }: { d: Detail }) {
  const canSeeInternal = useCanSeeInternal();
  if (!d.team_shap?.length) return null;
  const top = d.team_shap.reduce((a, x) => a + x.share, 0);
  return (
    <div className="space-y-1 rounded border border-foreground/10 p-3 text-sm">
      <p className="font-semibold">Mô hình dự báo dựa nhiều nhất vào</p>
      <ul className="space-y-0.5">
        {d.team_shap.map((x) => (
          <li key={x.feature} className="flex items-baseline gap-2">
            <span className={x.contrib > 0 ? "text-up" : "text-down"}>{x.contrib > 0 ? "▲" : "▼"}</span>
            <span className="flex-1">{x.name}{x.present === undefined ? "" : x.present ? " (có)" : " (không)"}</span>
            <span className="text-xs text-muted-foreground">{x.contrib > 0 ? "đẩy về mạnh hơn" : "đẩy về yếu hơn"} · {Math.round(x.share * 100)}%</span>
          </li>
        ))}
      </ul>
      <p className="text-[11px] text-muted-foreground">
        {canSeeInternal
          ? "Tính trực tiếp từ head 1 bằng TreeSHAP, không qua mô hình ngôn ngữ."
          : "Các yếu tố ảnh hưởng nhiều nhất đến dự báo, tính trực tiếp từ model (không do AI viết)."}{" "}
        % là phần ảnh hưởng trong tổng của mọi đặc trưng; 3 đặc trưng này chiếm {Math.round(top * 100)}%.
      </p>
    </div>
  );
}
