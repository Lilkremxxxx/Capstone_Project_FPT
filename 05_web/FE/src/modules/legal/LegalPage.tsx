import { useQuery } from "@tanstack/react-query";
import { ArrowLeft } from "lucide-react";
import { Link } from "react-router-dom";

import { apiRequest } from "@/shared/api/http";

type Doc = { title: string; updated: string; sections: { heading: string; body: string[] }[] };

/** Public page (no login): Google's consent screen and visitors link here. Text comes from GET /api/v1/legal/:doc. */
export function LegalPage({ doc }: { doc: "privacy" | "terms" }) {
  const q = useQuery({ queryKey: ["legal", doc], queryFn: () => apiRequest<Doc>(`/legal/${doc}`), staleTime: 3_600_000 });
  const other = doc === "privacy" ? { to: "/terms", label: "Điều khoản sử dụng" } : { to: "/privacy", label: "Chính sách quyền riêng tư" };
  return (
    <div className="min-h-dvh overflow-y-auto p-4 md:p-8">
      <article className="glass-card mx-auto max-w-3xl rounded-4xl p-6 md:p-10">
        <Link to="/login" className="mb-6 inline-flex items-center gap-1 text-sm text-muted-foreground hover:text-foreground"><ArrowLeft className="size-4" aria-hidden /> FinSTAR Console</Link>
        {q.data ? (
          <>
            <h1 className="text-3xl font-semibold tracking-tight">{q.data.title}</h1>
            <p className="mt-1 text-sm text-muted-foreground">Cập nhật lần cuối: {q.data.updated}</p>
            {q.data.sections.map((s) => (
              <section key={s.heading} className="mt-6">
                <h2 className="text-lg font-semibold">{s.heading}</h2>
                {s.body.map((p, i) => <p key={i} className="mt-2 leading-relaxed text-muted-foreground">{p}</p>)}
              </section>
            ))}
          </>
        ) : (
          <p className="text-muted-foreground">{q.isError ? "Không tải được nội dung." : "Đang tải…"}</p>
        )}
        <p className="mt-10 border-t border-foreground/10 pt-4 text-sm"><Link to={other.to} className="underline underline-offset-4">{other.label}</Link></p>
      </article>
    </div>
  );
}
