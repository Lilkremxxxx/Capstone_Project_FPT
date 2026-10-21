#!/usr/bin/env python3
"""
script/build_v2_3_recluster.py
--------------------------------------------------------------------------------
Tạo News V2.3 = V2.2 với gom cụm mới (Phase 6). Chỉ các cột phụ thuộc cụm đổi giá trị;
mọi cột khác giữ nguyên từng ô (script tự kiểm).

Gom cụm V2.3: thuật toán online V2.1 (run_online_causal_clustering_single_ticker, cụm sống
<= 36 giờ, so với bài đầu và bài mới nhất), với
- embedding bge-m3 (data_v2_3/embeddings_bgem3_v2_3.npz, build_embeddings_v2_3.py)
- ngưỡng cosine 0.787 (cùng phân vị cosine với 0.70 của BKAI)
- bỏ luật chặn ghép theo nhóm loại tin (get_catalyst_family)
Căn cứ: process/phase_6_embedding_upgrade_and_reclustering/PHASE_6_REPORT.md.

NLI tiếng Việt (Phase 4) cũng đổi sang bge-m3: cùng 2 câu neo, cùng công thức và ngưỡng
(nli_consistency_evaluator.py); phần DeBERTa tiếng Anh giữ nguyên. Vì is_quality_approved
nằm trong điều kiện lọc train-ready (build_causal_clustering_v2_1.py main, bước 8), train-ready
được lọc lại từ canonical: is_useful & is_company_subject & is_quality_approved & ~lookahead.

Cột thay đổi:
- canonical / train-ready / context: CLUSTER_COLS + label_cluster_* (F7, build_v2_2_hardening) + NLI_VI_COLS
- train-ready: thêm/bớt dòng theo is_quality_approved mới
- media: max_cluster_size_so_far, max_minutes_since_first_article (build_media_attention_v2_1)

Đầu vào:  data_v2_2/* (đóng băng, không ghi)
Đầu ra:   data_v2_3/{full_canonical_news,train_ready_multimodal_news,context_news,
          media_attention_by_session}_v2_3.parquet, v2_3_report.json, MANIFEST.json
--------------------------------------------------------------------------------
"""

import argparse
import hashlib
import json
import logging
import sys
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
import build_causal_clustering_v2_1 as clus                               # noqa: E402
from build_media_attention_v2_1 import compute_media_attention           # noqa: E402
from build_v2_2_hardening import step_f7_media_attention_labels          # noqa: E402
import build_embeddings_v2_3 as emb_v23                                  # noqa: E402
sys.path.insert(0, str(SCRIPT_DIR.parent / "process" / "phase_4_nli_verification_and_quality_evaluation"))
from nli_consistency_evaluator import ANCHOR_FINANCIAL_VI, ANCHOR_PROCEDURAL_VI  # noqa: E402

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

V2_DIR = SCRIPT_DIR.parent
IN_DIR = V2_DIR / "data_v2_2"
OUT_DIR = V2_DIR / "data_v2_3"
EMB_V2_2 = IN_DIR / "embeddings_bkai_v2_2.npz"
EMB_V2_3 = OUT_DIR / "embeddings_bgem3_v2_3.npz"
BENCH_CLUSTERS = Path("/media/zafkiel/WORK_SPACE2/finstar_runs/embed_bench_2026-10-21/clus/bgem3_0.79_nofam.parquet")

COSINE_THRESHOLD_V2_3 = 0.787
USE_FAMILY_RULE_V2_3 = False

TABLES = {
    "canonical": "full_canonical_news",
    "train": "train_ready_multimodal_news",
    "context": "context_news",
}
CLUSTER_COLS = [
    "cluster_id_causal", "cluster_size_causal", "log_cluster_size_causal",
    "is_cluster_head_causal", "minutes_since_first_article", "herfindahl_media_index_causal",
]
VELOCITY_COLS = ["news_velocity_30m_eligible", "news_velocity_60m_eligible",
                 "news_velocity_30m_raw", "news_velocity_60m_raw"]
LABEL_COLS = ["label_cluster_final_size", "label_cluster_final_n_sources",
              "label_cluster_final_size_useful", "label_cluster_span_hours"]
NLI_VI_COLS = ["nli_sim_financial_vi", "nli_sim_procedural_vi", "nli_margin_vi",
               "nli_consensus_score", "is_quality_approved", "data_quality_flag"]
MEDIA_CLUSTER_COLS = ["max_cluster_size_so_far", "max_minutes_since_first_article"]
MEDIA_KEY = ["ticker", "trade_date", "decision_regime"]


def load_emb(path: Path, article_ids: pd.Series) -> np.ndarray:
    z = np.load(path)
    pos = pd.Series(np.arange(len(z["article_id"])), index=z["article_id"])
    return z["emb"].astype(np.float32)[pos.loc[article_ids].values]


def run_clustering(can: pd.DataFrame, emb_path: Path, thr: float, family: bool) -> pd.DataFrame:
    """Gom cụm toàn bộ canonical theo thứ tự (ticker, thời gian), như build_causal_clustering_v2_1.main.
    Trả DataFrame index = article_id, cột CLUSTER_COLS + VELOCITY_COLS."""
    cols = ["article_id", "ticker", "publish_time", "source", "catalyst_type",
            "is_company_subject", "is_context_relevant"]
    df = can[cols].copy()
    df["_dt"] = pd.to_datetime(df.publish_time.astype(str).str.replace("T", " ").str.replace("Z", "").str[:19],
                               errors="coerce")
    df = df.sort_values(["ticker", "_dt"], kind="stable").reset_index(drop=True)
    E = load_emb(emb_path, df["article_id"])
    out = []
    for t, g in df.groupby("ticker", sort=True):
        r = clus.run_online_causal_clustering_single_ticker(g, t, E[g.index.values],
                                                            cosine_threshold=thr, use_family_rule=family)
        out.append(r[["article_id"] + CLUSTER_COLS + VELOCITY_COLS])
    return pd.concat(out).set_index("article_id")


def nli_vi_bgem3(can: pd.DataFrame, emb_path: Path) -> pd.DataFrame:
    """NLI Phase 4 với oracle tiếng Việt = bge-m3. Văn bản bài giống hệt văn bản embedding
    (đã kiểm: 0/39.397 khác), nên dùng lại embeddings_bgem3_v2_3.npz; chỉ encode 2 câu neo.
    Làm tròn, công thức đồng thuận và ngưỡng như nli_consistency_evaluator.py:139-141, 186-199.
    Trả DataFrame index = article_id, cột NLI_VI_COLS."""
    import torch
    device = "cuda:0" if torch.cuda.is_available() else "cpu"
    X = load_emb(emb_path, can["article_id"])
    anchor = emb_v23.encode([ANCHOR_PROCEDURAL_VI, ANCHOR_FINANCIAL_VI], device)
    out = pd.DataFrame(index=can["article_id"].values)
    out["nli_sim_financial_vi"] = np.round((X @ anchor[1]).astype(np.float64), 4)
    out["nli_sim_procedural_vi"] = np.round((X @ anchor[0]).astype(np.float64), 4)
    out["nli_margin_vi"] = np.round(out["nli_sim_financial_vi"] - out["nli_sim_procedural_vi"], 4)
    out["nli_consensus_score"] = np.round(0.5 * out["nli_margin_vi"] + 0.5 * can["nli_margin_en"].values, 4)
    useful = can["is_useful"].fillna(False).astype(bool).values
    cons = out["nli_consensus_score"].values
    fp = useful & (cons < -0.05)
    fn = ~useful & (cons > 0.15)
    out["is_quality_approved"] = (useful & (cons >= -0.05)) | (~useful & (cons <= 0.15))
    out["data_quality_flag"] = np.where(fp, "SUSPECTED_FALSE_POSITIVE",
                                        np.where(fn, "SUSPECTED_FALSE_NEGATIVE", "APPROVED_STABLE"))
    return out


def train_mask(can: pd.DataFrame) -> pd.Series:
    """Điều kiện train-ready của build_causal_clustering_v2_1.py main (bước 8)."""
    return ((can["is_useful"] == True) & (can["is_company_subject"] == True)          # noqa: E712
            & (can["is_quality_approved"] == True) & (can["is_suspected_intraday_lookahead"] == False))  # noqa: E712


def same_partition(a: pd.Series, b: pd.Series) -> bool:
    """Hai cách gán nhãn cụm (cùng index) có chia bài giống hệt nhau không (bỏ qua tên cụm)."""
    j = pd.DataFrame({"a": a, "b": b.reindex(a.index)})
    return bool(j.groupby("a").b.nunique().max() == 1 and j.groupby("b").a.nunique().max() == 1)


def cluster_stats(can: pd.DataFrame) -> dict:
    sizes = can.groupby("cluster_id_causal").size()
    useful = can[(can.is_useful == True) & (can.is_company_subject == True)]  # noqa: E712
    return {
        "n_clusters": int(len(sizes)),
        "articles_in_multi_article_clusters": round(float((can.cluster_id_causal.map(sizes) > 1).mean()), 4),
        "max_cluster_size": int(sizes.max()),
        "n_clusters_size_ge_10": int((sizes >= 10).sum()),
        "cluster_size_histogram": {str(k): int(v) for k, v in sizes.clip(upper=6).value_counts().sort_index().items()},
        "useful_company_articles": int(len(useful)),
        "useful_company_distinct_events": int(useful.cluster_id_causal.nunique()),
    }


def patch_table(df: pd.DataFrame, new_clu: pd.DataFrame, labels: pd.DataFrame, nli: pd.DataFrame) -> pd.DataFrame:
    """Ghi đè CLUSTER_COLS, NLI_VI_COLS và LABEL_COLS theo article_id, giữ nguyên thứ tự cột và dtype."""
    out = df.copy()
    aid = out["article_id"]
    for c in CLUSTER_COLS:
        out[c] = aid.map(new_clu[c]).astype(df[c].dtype).values
    for c in NLI_VI_COLS:
        out[c] = aid.map(nli[c]).astype(df[c].dtype).values
    lab = labels.set_index("cluster_id_causal")
    for c in LABEL_COLS:
        out[c] = out["cluster_id_causal"].map(lab[c]).astype(df[c].dtype).values
    return out


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-prod-check", action="store_true",
                    help="bỏ bước chạy lại cấu hình V2.2 (BKAI 0.75 + luật loại tin) để đối chiếu")
    args = ap.parse_args()
    t0 = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    assert EMB_V2_3.exists(), f"Chưa có {EMB_V2_3}; chạy build_embeddings_v2_3.py trước"

    old = {k: pd.read_parquet(IN_DIR / f"{v}_v2_2.parquet") for k, v in TABLES.items()}
    old_media = pd.read_parquet(IN_DIR / "media_attention_by_session_v2_2.parquet")
    can = old["canonical"]
    report = {"checks": {}}

    # 1. Đối chứng: code gom cụm + BKAI + cấu hình cũ phải tái lập đúng cụm V2.2
    if not args.skip_prod_check:
        prod = run_clustering(can, EMB_V2_2, clus.COSINE_THRESHOLD, True)
        st = can.set_index("article_id")
        ok_id = bool((prod.cluster_id_causal == st.cluster_id_causal.reindex(prod.index)).all())
        ok_all = all(np.allclose(prod[c].astype(float), st[c].reindex(prod.index).astype(float))
                     for c in CLUSTER_COLS[1:] + VELOCITY_COLS)
        logging.info(f"[check] V2.2 config reproduces stored clusters: ids={ok_id}, other cols={ok_all}")
        assert ok_id and ok_all, "Code gom cụm không tái lập được V2.2"
        report["checks"]["v2_2_config_reproduces_stored_clusters"] = True

    # 2. Gom cụm V2.3
    new_clu = run_clustering(can, EMB_V2_3, COSINE_THRESHOLD_V2_3, USE_FAMILY_RULE_V2_3)
    st = can.set_index("article_id")
    vel_same = all((new_clu[c] == st[c].reindex(new_clu.index)).all() for c in VELOCITY_COLS)
    assert vel_same, "Velocity không phụ thuộc cụm nhưng bị đổi"
    report["checks"]["velocity_columns_unchanged"] = True
    if BENCH_CLUSTERS.exists():
        b = pd.read_parquet(BENCH_CLUSTERS).set_index("article_id")["cluster_id"]
        ok = same_partition(new_clu.cluster_id_causal, b)
        logging.info(f"[check] same partition as evaluation config bgem3_0.79_nofam: {ok}")
        assert ok, "Cụm V2.3 khác cụm đã đánh giá"
        report["checks"]["same_partition_as_evaluated_config"] = True

    # 3. NLI tiếng Việt bằng bge-m3; nhãn F7 trên canonical mới; vá canonical + context
    old_train_mask = train_mask(can)
    assert set(can.loc[old_train_mask, "article_id"]) == set(old["train"]["article_id"]), "Không tái lập được tập train V2.2"
    report["checks"]["v2_2_train_set_reproduced_from_canonical"] = True
    nli = nli_vi_bgem3(can, EMB_V2_3)
    can_tmp = can.copy()
    for c in CLUSTER_COLS:
        can_tmp[c] = can_tmp["article_id"].map(new_clu[c]).astype(can[c].dtype).values
    labels = step_f7_media_attention_labels(can_tmp)
    new = {k: patch_table(old[k], new_clu, labels, nli) for k in ("canonical", "context")}
    nc = new["canonical"]
    assert int((nc.label_cluster_final_size < nc.cluster_size_causal).sum()) == 0, "F7: final_size < size_causal"

    # train-ready = canonical lọc lại (train-ready V2.2 là tập con đúng từng ô, cùng thứ tự, của canonical)
    m_new = train_mask(nc)
    new["train"] = nc.loc[m_new, list(old["train"].columns)].reset_index(drop=True)
    kept = old["train"].set_index("article_id")
    shared = new["train"].set_index("article_id").loc[kept.index.intersection(new["train"]["article_id"])]
    report["train_ready_membership"] = {
        "v2_2": int(len(old["train"])), "v2_3": int(len(new["train"])),
        "removed": int((old_train_mask & ~m_new).sum()), "added": int((~old_train_mask & m_new).sum()),
        "useful_flagged_false_positive": {"v2_2_bkai": int((can.data_quality_flag == "SUSPECTED_FALSE_POSITIVE").sum()),
                                          "v2_3_bgem3": int((nc.data_quality_flag == "SUSPECTED_FALSE_POSITIVE").sum())},
    }
    for k in TABLES:
        assert list(new[k].columns) == list(old[k].columns)
        if k == "train":
            o, n = kept.loc[shared.index].reset_index(), shared.reset_index()
        else:
            assert len(new[k]) == len(old[k])
            o, n = old[k], new[k]
        changed = [c for c in o.columns if not n[c].equals(o[c])]
        assert set(changed) <= set(CLUSTER_COLS + LABEL_COLS + NLI_VI_COLS), f"{k}: cột ngoài phạm vi bị đổi {changed}"
        report.setdefault("rows_changed", {})[k] = {
            c: int((n[c] != o[c]).sum()) for c in CLUSTER_COLS[1:] + LABEL_COLS + NLI_VI_COLS}
    report["checks"]["only_cluster_label_nli_columns_changed"] = True

    # 4. Media
    media = compute_media_attention(nc)
    assert media[MEDIA_KEY].equals(old_media[MEDIA_KEY]), "Khoá media đổi"
    m_changed = [c for c in old_media.columns if not media[c].equals(old_media[c])]
    assert set(m_changed) <= set(MEDIA_CLUSTER_COLS), f"media: cột ngoài phạm vi bị đổi {m_changed}"
    report["checks"]["media_only_cluster_columns_changed"] = True
    report["rows_changed"]["media"] = {c: int((media[c] != old_media[c]).sum()) for c in MEDIA_CLUSTER_COLS}

    # 5. Ghi
    paths = {k: OUT_DIR / f"{v}_v2_3.parquet" for k, v in TABLES.items()}
    for k, p in paths.items():
        new[k].to_parquet(p, index=False)
    p_media = OUT_DIR / "media_attention_by_session_v2_3.parquet"
    media.to_parquet(p_media, index=False)

    report.update({
        "version": "V2.3",
        "timestamp": datetime.now(timezone(timedelta(hours=7))).isoformat(timespec="seconds"),
        "base": "data_v2_2 (frozen 2026-10-16), mọi cột ngoài phạm vi giữ nguyên từng ô",
        "clustering": {
            "algorithm": "build_causal_clustering_v2_1.run_online_causal_clustering_single_ticker",
            "embedding": "BAAI/bge-m3 rev 5617a9f6, CLS, L2, fp16, max 512, text 'title. sum_event_vi'",
            "cosine_threshold": COSINE_THRESHOLD_V2_3,
            "catalyst_family_rule": USE_FAMILY_RULE_V2_3,
            "max_cluster_lifespan_hours": clus.MAX_CLUSTER_LIFESPAN_HOURS,
        },
        "cluster_stats": {"v2_2": cluster_stats(can), "v2_3": cluster_stats(nc)},
        "label_only_columns": LABEL_COLS,
        "nli": "oracle tiếng Việt = bge-m3 (cùng câu neo, công thức, ngưỡng); DeBERTa tiếng Anh giữ nguyên",
        "seconds": round(time.time() - t0, 1),
    })
    # giữ các mục của báo cáo V2.2 (relabel_rules, adjudication, ...) để test và pipeline hằng ngày đọc được
    rep_v22 = json.loads((IN_DIR / "v2_2_hardening_report.json").read_text(encoding="utf-8"))
    out_report = {**rep_v22, "v2_3_recluster": report, "version": "V2.3",
                  "label_only_columns": rep_v22["label_only_columns"]}
    p_rep = OUT_DIR / "v2_3_report.json"
    p_rep.write_text(json.dumps(out_report, ensure_ascii=False, indent=2), encoding="utf-8")

    man = json.loads((IN_DIR / "MANIFEST.json").read_text(encoding="utf-8"))
    files = {}
    for k, p in paths.items():
        files[p.name] = {"rows": len(new[k]), "cols": len(new[k].columns), "sha256": sha256(p), "bytes": p.stat().st_size}
    files[p_media.name] = {"rows": len(media), "cols": len(media.columns), "sha256": sha256(p_media),
                           "bytes": p_media.stat().st_size}
    files[EMB_V2_3.name] = {"rows": int(len(nc)), "dim": 1024, "keys": ["article_id", "emb"], "sha256": sha256(EMB_V2_3),
                            "model": "BAAI/bge-m3", "revision": "5617a9f61b028005a4858fdac845db406aefb181",
                            "pooling": "cls", "text": "title + \". \" + sum_event_vi"}
    files[p_rep.name] = {"sha256": sha256(p_rep)}
    man.update({
        "dataset": "Capstone News V2.3",
        "frozen_at": report["timestamp"],
        "base": "data_v2_2 (frozen 2026-10-16); V2.3 chỉ đổi gom cụm (Phase 6)",
        "build_order": ["script/build_embeddings_v2_3.py", "script/build_v2_3_recluster.py"],
        "tests": "NEWS_DATA_VERSION=v2_3 python3 -m pytest -q script/test_v2_2_dataset.py",
        "files": files,
        "changed_vs_v2_2": {"canonical/train/context": CLUSTER_COLS[1:] + LABEL_COLS + NLI_VI_COLS + ["cluster_id_causal (tên cụm)"],
                            "train_rows": report["train_ready_membership"],
                            "media": MEDIA_CLUSTER_COLS,
                            "embeddings": "embeddings_bgem3_v2_3.npz (1024 chiều) thay embeddings_bkai_v2_2.npz"},
    })
    man["recommended"]["text"] = ("content (use digest_target_snippet when is_multi_ticker_digest), "
                                  "or embeddings_bgem3_v2_3.npz joined by article_id")
    (OUT_DIR / "MANIFEST.json").write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")

    s2, s3 = report["cluster_stats"]["v2_2"], report["cluster_stats"]["v2_3"]
    logging.info(f"clusters {s2['n_clusters']} -> {s3['n_clusters']}; distinct useful events "
                 f"{s2['useful_company_distinct_events']} -> {s3['useful_company_distinct_events']}; "
                 f"max size {s2['max_cluster_size']} -> {s3['max_cluster_size']}")
    logging.info(f"train-ready: {json.dumps(report['train_ready_membership'])}")
    logging.info(f"rows changed: {json.dumps(report['rows_changed'])}")
    logging.info(f"✅ V2.3 written to {OUT_DIR} in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
