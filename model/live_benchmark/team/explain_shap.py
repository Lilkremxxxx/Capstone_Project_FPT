"""Giải thích trung thực cho head 1 live (MHQc_live): đóng góp TreeSHAP từng đặc trưng → bảng benchmark.team_shap cho web.

Chạy trên minipc, sau publish_db.py (night.sh), bằng venv riêng có lightgbm (không đụng env lb):
    ~/lb_runner/.venv_shap/bin/python team/explain_shap.py [--force]

- Không train, không đổi dự báo đã niêm phong: chỉ đọc team.json đã niêm phong + đúng file live_feats của phiên + đúng 25 cây.
- Tự kiểm: tính lại điểm MHQc từ cây; lệch điểm đã niêm phong > 1e-4 ở bất kỳ mã nào thì bỏ cả phiên (không hiển thị).
- Đóng góp = TB 25 cây của (SHAP lớp UP − SHAP lớp DOWN), theo điểm thô. Tổng đóng góp + gốc = đúng độ nghiêng thô của mô hình.
  Điểm cuối là hạng trong ngày trên 47 mã nên không cộng tuyến tính; độ nghiêng cùng chiều với nó (Spearman 0,95 trên val).
- Bảng là dữ liệu dẫn xuất (tính lại được bất cứ lúc nào), không thuộc phần niêm phong.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LB = HERE.parent
if os.environ.get("FINSTAR_TASK"):  # bố cục máy chủ (Seperate_task/: models/, b2/)
    TASK = Path(os.environ["FINSTAR_TASK"])
    os.environ.setdefault("FINSTAR_PARQUET", str(TASK.parent / "ready_to_train_v4_4.parquet"))
    MODEL, LIVE = TASK / "models/MHQc_live", TASK / "b2"
else:  # bố cục thư mục nộp: model/weights/MHQc_live, model/live
    MODEL, LIVE = LB.parent / "weights" / "MHQc_live", LB.parent / "live"
FEATS = LIVE / "daily"
sys.path.insert(0, str(LIVE))
import predict_live as PL  # noqa: E402  (frozen_context: ngành + 2 cột chính sách, y như lúc dự báo)

UP, DOWN = 2, 1  # thứ tự lớp của booster = FLAT / DOWN / UP
TOP = 3
NAME = {
    "tech.obi5": "chênh lệch lệnh mua/bán 5 phiên", "tech.szr5": "cỡ lệnh mua so với lệnh bán 5 phiên",
    "tech.hit_up5": "số phiên chạm trần 5 phiên", "tech.hit_dn5": "số phiên chạm sàn 5 phiên", "tech.ret5": "lợi suất 5 phiên",
    "tech.ma20gap": "khoảng cách giá tới MA20", "tech.ma20_50": "MA20 so với MA50", "tech.mom_120_20": "đà giá 6 tháng",
    "tech.dist_hi252": "khoảng cách tới đỉnh 1 năm", "tech.dist_lo252": "khoảng cách tới đáy 1 năm", "tech.gap": "khoảng trống giá mở cửa",
    "tech.vol20": "biến động 20 phiên", "tech.bbw": "độ rộng dải Bollinger", "tech.logval20": "giá trị giao dịch 20 phiên",
    "tech.volratio": "khối lượng so với trung bình", "tech.size": "vốn hoá", "tech.beta60": "beta 60 phiên",
    "tech.rs20": "sức mạnh so với thị trường 20 phiên", "tech.fnet5": "khối ngoại mua/bán ròng 5 phiên",
    "tech.fown": "tỷ lệ sở hữu nước ngoài", "tech.fown_chg20": "thay đổi sở hữu nước ngoài 20 phiên",
    "tech.m_foreign": "thiếu dữ liệu khối ngoại", "trade.close_vs_ref": "giá đóng cửa so với tham chiếu",
    "trade.range_vs_ref": "biên độ phiên", "trade.body_vs_ref": "thân nến so với tham chiếu",
    "trade.log_matched_value": "giá trị khớp lệnh trong phiên", "trade.foreign_net_share": "tỷ trọng mua/bán ròng của khối ngoại",
    "trade.foreign_gross_share": "tỷ trọng giao dịch của khối ngoại", "media.media_has_row": "có tin trong ngày",
    "media.media_company_news_volume_total": "số tin về doanh nghiệp", "media.media_company_news_volume_useful": "số tin hữu ích",
    "media.media_company_news_volume_noise": "số tin nhiễu", "media.media_useful_news_ratio": "tỷ lệ tin hữu ích",
    "media.media_counterparty_news_volume": "tin về đối tác", "media.media_sector_macro_context_volume": "tin ngành và vĩ mô",
    "media.media_total_context_volume": "tổng lượng tin bối cảnh", "media.media_unique_sources_count": "số nguồn báo đưa tin",
    "media.media_source_hhi": "độ tập trung nguồn tin", "media.media_max_cluster_size_so_far": "cụm tin lớn nhất",
    "media.media_max_minutes_since_first_article": "thời gian từ tin đầu tiên", "media.media_news_velocity_30m_sum": "tốc độ ra tin 30 phút",
    "media.media_news_velocity_60m_sum": "tốc độ ra tin 60 phút", "media.media_has_earnings_news": "tin kết quả kinh doanh",
    "media.media_has_corporate_action": "tin sự kiện doanh nghiệp", "media.media_has_debt_news": "tin về nợ",
    "media.news_n_articles_5s": "số bài báo 5 phiên", "macro.usd_ret5": "tỷ giá USD 5 phiên", "macro.usd_ret20": "tỷ giá USD 20 phiên",
    "macro.usd_vol20": "biến động tỷ giá", "macro.brent_ret5": "giá dầu 5 phiên", "macro.brent_ret20": "giá dầu 20 phiên",
    "macro.brent_vol20": "biến động giá dầu", "macro.spx_ret1": "S&P 500 phiên trước", "macro.spx_ret5": "S&P 500 5 phiên",
    "macro.vni_ret5": "VN-Index 5 phiên", "macro.vni_ret20": "VN-Index 20 phiên", "macro.vni_vol20": "biến động VN-Index",
    "macro.vni_dd252": "VN-Index so với đỉnh 1 năm", "macro.policy_refi_rate": "lãi suất tái cấp vốn",
    "macro.policy_last_change_pp": "lần đổi lãi suất gần nhất", "macro.policy_recent_change": "NHNN vừa đổi lãi suất",
    "cal.days_since_quarter_end": "số ngày từ cuối quý", "cal.reporting_window": "mùa báo cáo", "cal.days_from_tet": "khoảng cách tới Tết",
    "sector": "ngành của mã",
}
DDL = """create table if not exists benchmark.team_shap (
  session date, ticker text, tilt real, drivers jsonb, model_manifest_sha256 text, computed_at timestamptz default now(),
  primary key (session, ticker));"""


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def boosters(man):
    out = []
    for h in man["horizons"]:
        for s in man["seeds"]:
            f = MODEL / f"h{h}_s{s}.txt"
            assert sha(f) == man["sha256"][f.name], f"sha256 {f.name} khác manifest"
            out.append((h, lgb.Booster(model_file=str(f))))
    return out


def explain(F, dates, man, bs):
    """-> (điểm MHQc y như train_final.predict, đóng góp n×k, gốc n)."""
    n, k = len(F), len(man["features"])
    tot, ranks = np.zeros((n, k + 1)), []
    for h in man["horizons"]:
        P = 0
        for hh, b in bs:
            if hh != h:
                continue
            seed_pred = b.predict(F) / len(man["seeds"])
            P = P + seed_pred
            c = b.predict(F, pred_contrib=True).reshape(n, 3, k + 1)
            tot += (c[:, UP] - c[:, DOWN]) / len(bs)
        ranks.append(pd.Series(P[:, 2] - P[:, 1]).groupby(np.asarray(dates)).rank(pct=True).to_numpy())
    return np.mean(ranks, 0), tot[:, :k], tot[:, k]


def drivers(c, x, feats):
    a = np.abs(c)
    out = []
    for j in np.argsort(-a)[:TOP]:
        f = feats[j]
        share = a[j] / a.sum()
        d = {"feature": f, "name": NAME.get(f, f), "contrib": round(float(c[j]), 4), "share": round(float(share), 3)}
        if f.split(".")[-1].startswith(("media_has_", "m_", "reporting", "policy_recent")) and not pd.isna(x[j]):
            d["present"] = bool(x[j] == 1)
        out.append(d)
    return out


def session_rows(day, man, bs, sector, pol, uni):
    team = json.loads((LB / "predictions" / day / "team.json").read_text(encoding="utf-8"))
    fp = FEATS / f"live_feats_{day}.parquet"
    fps = [fp] if fp.exists() else sorted(LIVE.glob("live_feats_*.parquet"))  # 22–26/10: file gộp back-fill
    if fps:
        frames = []
        for f in fps:
            frames.append(pd.read_parquet(f))
        X = pd.concat(frames)
    else:
        X = pd.DataFrame(columns=["ticker", "date"])
    keep = X.ticker.isin(uni) & (X.date == pd.Timestamp(day))
    X = X[keep].copy()
    for c, v in pol.items():
        X[c] = v
    X["sector"] = pd.Categorical(X.ticker.map(sector), categories=man["sector_categories"])
    X = X.sort_values(["date", "ticker"]).reset_index(drop=True)
    F = X[man["features"]]
    score, C, base = explain(F, X["date"].to_numpy(), man, bs)
    sealed = {p["ticker"]: p["score"] for p in team["predictions"]}
    if X.empty:
        return None, "không có đặc trưng của phiên"
    if set(sealed) != set(X.ticker):
        return None, f"mã lệch: {len(sealed)} niêm phong / {len(X)} đặc trưng"
    gaps = []
    for t, s in zip(X.ticker, score):
        gaps.append(abs(sealed[t] - s))
    gap = max(gaps)
    if gap > 1e-4:
        return None, f"điểm tính lại lệch điểm niêm phong {gap:.4f}"
    rows = []
    for i, t in enumerate(X.ticker):
        tilt = round(float(C[i].sum()), 4)
        top_drivers = drivers(C[i], F.iloc[i].to_numpy(), man["features"])
        rows.append({"session": day, "ticker": t, "tilt": tilt,
                     "drivers": json.dumps(top_drivers, ensure_ascii=False),
                     "model_manifest_sha256": team["model_manifest_sha256"]})
    return rows, f"ok, lệch điểm tối đa {gap:.1e}"


def load(df):
    d = LB / "db_load_shap"
    d.mkdir(exist_ok=True)
    df.to_csv(d / "team_shap.csv", index=False)
    sql = [DDL, "begin;", "create temp table s (like benchmark.team_shap including defaults) on commit drop;",
           "\\copy s (session,ticker,tilt,drivers,model_manifest_sha256) from '/tmp/shap_load/team_shap.csv' csv header",
           "insert into benchmark.team_shap (session,ticker,tilt,drivers,model_manifest_sha256) "
           "select session,ticker,tilt,drivers,model_manifest_sha256 from s on conflict (session, ticker) do update "
           "set tilt = excluded.tilt, drivers = excluded.drivers, model_manifest_sha256 = excluded.model_manifest_sha256, "
           "computed_at = now();", "commit;", "select count(*) from benchmark.team_shap;"]
    (d / "load.sql").write_text("\n".join(sql) + "\n")
    cmd = (f"cd ~/FPT_Capstone && set -a && . ./.env && set +a && docker exec postgres rm -rf /tmp/shap_load && "
           f"docker cp {d} postgres:/tmp/shap_load && docker exec -e PGPASSWORD=\"$PG_PASSWORD\" postgres "
           "psql -v ON_ERROR_STOP=1 -At -U \"$PG_USER\" -d fin_cap -f /tmp/shap_load/load.sql")
    r = subprocess.run(["bash", "-c", cmd], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("DB load failed:\n" + r.stderr[-2000:])
    print("benchmark.team_shap:", r.stdout.split()[-1], "dòng")


def done_sessions():
    cmd = ("cd ~/FPT_Capstone && set -a && . ./.env && set +a && docker exec -e PGPASSWORD=\"$PG_PASSWORD\" postgres "
           "psql -At -U \"$PG_USER\" -d fin_cap -c \"select distinct session from benchmark.team_shap\"")
    r = subprocess.run(["bash", "-c", cmd], capture_output=True, text=True)
    return set(r.stdout.split()) if r.returncode == 0 else set()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="tính lại cả phiên đã có")
    a = ap.parse_args()
    man = json.loads((MODEL / "manifest.json").read_text(encoding="utf-8"))
    universe_file = json.loads((LB / "universe.json").read_text(encoding="utf-8"))
    uni = universe_file["tickers"]
    sys.path.insert(0, str(LB))
    import lib  # ledger() đã bỏ phiên void
    sealed = sorted({e["session"] for e in lib.ledger() if "team.json" in e["files"]})
    todo = [d for d in sealed if a.force or d not in done_sessions()]
    if not todo:
        print("team_shap: không có phiên mới")
        return
    bs, (sector, pol) = boosters(man), PL.frozen_context()
    out = []
    for day in todo:
        rows, msg = session_rows(day, man, bs, sector, pol, uni)
        print(day, msg)
        out += rows or []
    if out:
        load(pd.DataFrame(out))


if __name__ == "__main__":
    main()
