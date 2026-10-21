#!/usr/bin/env python3
"""
News/daily/v2_steps.py
--------------------------------------------------------------------------------
Stage B building blocks = the V2 / V2.1 / V2.2 post-LLM steps, reused for new rows,
with the V2.3 changes (News/v2/README_V2_3.md): bge-m3 embedding (build_embeddings_v2_3),
NLI vi oracle = bge-m3 (build_v2_3_recluster.nli_vi_bgem3), clustering at 0.787 without
the catalyst-family rule.

Rule: import the original function when it is importable; when the logic lives
inside a batch main(), copy the minimal lines here with a "vendored from
file:line" comment and keep the math identical. Nothing in News/v2 is modified.

Paths below are relative to News/v2/.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

V2_DIR = Path(__file__).resolve().parent.parent / "v2"
for _p in (V2_DIR, V2_DIR / "script",
           V2_DIR / "process" / "phase_4_nli_verification_and_quality_evaluation",
           V2_DIR / "process" / "phase_5_multimodal_dataset_export_and_hardening"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import vn_trading_calendar as cal                                   # script/vn_trading_calendar.py
from vn_trading_calendar import classify_news_session_regime, get_next_trading_day, is_trading_day
from export_multimodal_dataset import is_entity_verified, COMPANY_ALIASES  # noqa: F401  (phase_5)
from nli_consistency_evaluator import (                              # phase_4
    ANCHOR_FINANCIAL_VI, ANCHOR_PROCEDURAL_VI, HYPO_MATERIAL_EN, HYPO_PROCEDURAL_EN, safe_str,
)
from build_causal_clustering_v2_1 import (                           # script/build_causal_clustering_v2_1.py
    MAX_CLUSTER_LIFESPAN_HOURS, calculate_hhi, detect_suspected_lookahead, get_catalyst_family,
)
import build_embeddings_v2_3 as emb_v23                              # script/build_embeddings_v2_3.py
from build_v2_3_recluster import COSINE_THRESHOLD_V2_3, USE_FAMILY_RULE_V2_3  # script/build_v2_3_recluster.py
from build_v2_2_hardening import (                                   # script/build_v2_2_hardening.py
    prepare_ohlcv_data, step_f2_publish_time, step_f3_multi_ticker_digest, step_f4_apply_plausibility,
    step_f7_media_attention_labels,
)
from apply_label_fixes_v2_2 import apply_rules                        # script/apply_label_fixes_v2_2.py
from script.merge_adjudication_v2_2 import FIELDS, FIELD_BASE, FIELD_SHORT, merge_single_field
from script.apply_adjudication_v2_2 import apply_f4_rules_adj, apply_to_dataset

# ------------------------------------------------------------------------------
# Models: bge-m3 as V2.3 (build_embeddings_v2_3: ~/models/bge-m3 or revision 5617a9f6); DeBERTa as V2
# ------------------------------------------------------------------------------
EMB_DIM = emb_v23.EMB_DIM                                          # 1024
MODEL_DEBERTA = "cross-encoder/nli-deberta-v3-small"
DEBERTA_REVISION = "fa2804872c3b4bd748f38c0185cc85775361e735"   # only snapshot in the HF cache used by V2
MAX_LEN = 192      # DeBERTa NLI (V2)
BATCH_SIZE = 128   # V2 batch size; padding is per batch, as in V2

# ------------------------------------------------------------------------------
# 2027 holidays (calendar module only lists 2020-2026).
# Source: Bộ luật Lao động 2019 art. 112 + exchange practice; official HOSE/HNX
# 2027 notice NOT published yet (checked 2026-10-19). Fixed-date days are firm;
# Tết / Giỗ Tổ / bridge days are PROVISIONAL (mirror 2024, the last year with
# Mùng 1 Tết on a Saturday: Thu..Wed). Update when HNX publishes the 2027 schedule.
# ------------------------------------------------------------------------------
VN_STOCK_HOLIDAYS_2027_FIRM = {
    "2027-01-01",  # Tết Dương lịch (Fri)
    "2027-04-30",  # 30/4 (Fri)
    "2027-05-03",  # nghỉ bù 1/5 (Sat -> Mon)
    "2027-09-02",  # Quốc khánh (Thu)
}
VN_STOCK_HOLIDAYS_2027_PROVISIONAL = {
    "2027-02-04", "2027-02-05", "2027-02-08", "2027-02-09", "2027-02-10",  # Tết Đinh Mùi (Mùng 1 = Sat 2027-02-06)
    "2027-04-16",  # Giỗ Tổ 10/3 âm lịch (Fri), computed date
    "2027-09-03",  # Quốc khánh 2nd day (Fri), assumed after 2/9
}
VN_STOCK_HOLIDAYS_2027 = VN_STOCK_HOLIDAYS_2027_FIRM | VN_STOCK_HOLIDAYS_2027_PROVISIONAL
# in-place update: is_trading_day() reads the module global set
cal.VN_STOCK_HOLIDAYS.update(datetime.strptime(d, "%Y-%m-%d").date() for d in VN_STOCK_HOLIDAYS_2027)

# F6: frozen catalyst_group map (v2_2_hardening_report.json -> relabel_rules.catalyst_group_update.mapping,
# the map apply_label_fixes_v2_2.update_catalyst_group:186-196 applied to catalyst_type_fixed).
_REPORT = V2_DIR / "data_v2_2" / "v2_2_hardening_report.json"
CATALYST_GROUP_MAP: Dict[str, str] = json.loads(_REPORT.read_text(encoding="utf-8"))[
    "relabel_rules"]["catalyst_group_update"]["mapping"]

FEAT_MASK_SPANS = [  # vendored from process/phase_5.../export_multimodal_dataset.py:164-175
    ("feat_net_profit_vnd", "mask_net_profit"),
    ("feat_revenue_vnd", "mask_revenue"),
    ("feat_pre_tax_profit_vnd", "mask_pre_tax_profit"),
    ("feat_yoy_growth_pct", "mask_yoy_growth"),
    ("cash_dividend_pct", "mask_cash_dividend"),
    ("stock_dividend_pct", "mask_stock_dividend"),
    ("feat_shares_volume", "mask_shares_volume"),
    ("feat_deal_value_vnd", "mask_deal_value"),
    ("feat_ownership_pct_target", "mask_ownership_pct_target"),
    ("feat_ownership_pct_change", "mask_ownership_pct_change"),
]


def parse_dt(s: pd.Series) -> pd.Series:
    """The V2 timestamp parse used by clustering / lookahead / media
    (build_causal_clustering_v2_1.py:173-176, build_media_attention_v2_1.py:62-65)."""
    return pd.to_datetime(s.astype(str).str.replace("T", " ").str.replace("Z", "").str[:19], errors="coerce")


# ------------------------------------------------------------------------------
# Step 6: Phase 5 export
# ------------------------------------------------------------------------------
def phase5_export(df: pd.DataFrame) -> pd.DataFrame:
    """Vendored from process/phase_5.../export_multimodal_dataset.py:177-209
    (masks + NaN->0, text_summary_vi/en, is_entity_aligned). market_session_regime
    (line 158) is skipped: V2.1 overwrites it with effective_session."""
    df = df.copy()
    for feat_col, mask_col in FEAT_MASK_SPANS:
        actual_col = feat_col if feat_col in df.columns else f"feat_{feat_col}"
        if actual_col in df.columns:
            s_num = pd.to_numeric(df[actual_col], errors="coerce")
            df[mask_col] = ((s_num.notna()) & (s_num != 0)).astype(int)
            df[actual_col] = s_num.fillna(0.0)
        else:
            df[actual_col] = 0.0
            df[mask_col] = 0
    df["text_summary_vi"] = (
        df["sum_event_vi"].fillna("").astype(str) + " " +
        df["sum_context_vi"].fillna("").astype(str) + " " +
        df["sum_transmission_vi"].fillna("").astype(str)
    ).str.strip()
    df["text_summary_en"] = (
        df["sum_event_en"].fillna("").astype(str) + " " +
        df["sum_context_en"].fillna("").astype(str) + " " +
        df["sum_transmission_en"].fillna("").astype(str)
    ).str.strip()
    df["is_entity_aligned"] = [
        is_entity_verified(str(r.get("ticker", "")), str(r.get("title", "")), str(r.get("content", "")))
        for _, r in df.iterrows()
    ]
    return df


# ------------------------------------------------------------------------------
# Models
# ------------------------------------------------------------------------------
def pick_device(device: str = "auto", min_free_gb: float = 2.0) -> str:
    import torch
    if device != "auto":
        return device
    if torch.cuda.is_available():
        try:
            free, _ = torch.cuda.mem_get_info()
            if free >= min_free_gb * 1024 ** 3:
                return "cuda:0"
        except Exception:
            pass
    return "cpu"


def _snapshot(repo: str, revision: str) -> str:
    from huggingface_hub import snapshot_download
    try:
        return snapshot_download(repo, revision=revision, local_files_only=True)
    except Exception:
        return snapshot_download(repo, revision=revision)


class Models:
    """Lazily loaded bge-m3 bi-encoder (kept between calls) + DeBERTa NLI cross-encoder."""

    def __init__(self, device: str = "auto"):
        self.device = pick_device(device)
        self._bgem3 = None
        self._deb = None

    def bgem3(self):
        if self._bgem3 is None:
            self._bgem3 = emb_v23.load_model(self.device)
        return self._bgem3

    def deberta(self):
        if self._deb is None:
            from transformers import AutoModelForSequenceClassification, AutoTokenizer
            p = _snapshot(MODEL_DEBERTA, DEBERTA_REVISION)
            tok = AutoTokenizer.from_pretrained(p)
            mod = AutoModelForSequenceClassification.from_pretrained(p).to(self.device).eval()
            self._deb = (tok, mod)
        return self._deb

    def encode_vi(self, texts: List[str]) -> np.ndarray:
        """bge-m3 CLS + L2 = build_embeddings_v2_3.encode (length-sorted batches of 64, float16 values)."""
        if not texts:
            return np.zeros((0, EMB_DIM), dtype=np.float32)
        return emb_v23.encode(list(texts), self.device, model=self.bgem3())

    def entail_probs(self, premises: List[str], hypothesis: str, batch_size: int = BATCH_SIZE) -> np.ndarray:
        """Vendored from nli_consistency_evaluator.py:154-182."""
        import torch
        tok, mod = self.deberta()
        id2label = mod.config.id2label
        entail_idx = [k for k, v in id2label.items() if "entail" in v.lower()][0]
        res: List[float] = []
        for i in range(0, len(premises), batch_size):
            pairs = [(p, hypothesis) for p in premises[i: i + batch_size]]
            inp = tok(pairs, padding=True, truncation=True, max_length=MAX_LEN, return_tensors="pt").to(self.device)
            with torch.no_grad():
                res.extend(mod(**inp).logits.softmax(dim=-1)[:, entail_idx].cpu().numpy().tolist())
        return np.asarray(res, dtype=np.float64)


# ------------------------------------------------------------------------------
# Step 9: embedding text recipe ("title. sum_event_vi", build_embeddings_v2_3.embedding_texts)
# ------------------------------------------------------------------------------
embedding_texts = emb_v23.embedding_texts


# ------------------------------------------------------------------------------
# Step 7: Phase 4 NLI
# ------------------------------------------------------------------------------
def phase4_nli(df: pd.DataFrame, models: Models, emb: np.ndarray) -> pd.DataFrame:
    """Vendored from nli_consistency_evaluator.py:110-212 (anchors, premises,
    rounding, consensus thresholds -0.05 / 0.15, flags), with the V2.3 vi oracle:
    bge-m3 on the article embedding `emb` (embedding_texts rows), as
    build_v2_3_recluster.nli_vi_bgem3 (anchors encoded together, sims float32 -> float64)."""
    df = df.copy()
    anchor = models.encode_vi([ANCHOR_PROCEDURAL_VI, ANCHOR_FINANCIAL_VI])
    v_proc, v_fin = anchor[0], anchor[1]
    sim_proc = (emb @ v_proc).astype(np.float64) if len(emb) else np.zeros(0)
    sim_fin = (emb @ v_fin).astype(np.float64) if len(emb) else np.zeros(0)
    df["nli_sim_financial_vi"] = np.round(sim_fin, 4)
    df["nli_sim_procedural_vi"] = np.round(sim_proc, 4)
    df["nli_margin_vi"] = np.round(df["nli_sim_financial_vi"] - df["nli_sim_procedural_vi"], 4)

    en_premises = []
    for _, r in df.iterrows():                                     # :157-161
        ev_en = safe_str(r.get("sum_event_en"))
        title = safe_str(r.get("title"))
        en_premises.append(ev_en if len(ev_en) > 15 else title)
    df["nli_p_entail_material_en"] = np.round(models.entail_probs(en_premises, HYPO_MATERIAL_EN), 4)
    df["nli_p_entail_procedural_en"] = np.round(models.entail_probs(en_premises, HYPO_PROCEDURAL_EN), 4)
    df["nli_margin_en"] = np.round(df["nli_p_entail_material_en"] - df["nli_p_entail_procedural_en"], 4)

    df["nli_consensus_score"] = np.round(0.5 * df["nli_margin_vi"] + 0.5 * df["nli_margin_en"], 4)
    useful_mask = df["is_useful"].fillna(False).astype(bool) == True  # noqa: E712
    rejected_mask = ~useful_mask
    tp = useful_mask & (df["nli_consensus_score"] >= -0.05)
    fp = useful_mask & (df["nli_consensus_score"] < -0.05)
    tn = rejected_mask & (df["nli_consensus_score"] <= 0.15)
    fn = rejected_mask & (df["nli_consensus_score"] > 0.15)
    df["is_quality_approved"] = tp | tn
    df["data_quality_flag"] = "APPROVED_STABLE"
    df.loc[fp, "data_quality_flag"] = "SUSPECTED_FALSE_POSITIVE"
    df.loc[fn, "data_quality_flag"] = "SUSPECTED_FALSE_NEGATIVE"
    return df


# ------------------------------------------------------------------------------
# Step 8: calendar + entity/context flags + lookahead
# ------------------------------------------------------------------------------
def calendar_and_flags(df: pd.DataFrame) -> pd.DataFrame:
    """Vendored from build_causal_clustering_v2_1.py:379-409."""
    df = df.copy()
    session_df = pd.DataFrame(df["publish_time"].apply(classify_news_session_regime).tolist(), index=df.index)
    for c in ("time_of_day_bucket", "effective_trade_date", "effective_session", "is_trading_day_published"):
        df[c] = session_df[c]
    df["market_session_regime"] = df["effective_session"]

    is_subject_role = df["target_entity_role"].astype(str).isin(["subject", "target_company_under_action"])
    is_company_scope = df["relevance_scope"].astype(str).isin(["company_specific", "multi_company"])
    is_aligned = df["is_entity_aligned"] == True  # noqa: E712
    df["is_company_subject"] = (is_subject_role & is_aligned & is_company_scope)
    is_counterparty_role = df["target_entity_role"].astype(str).isin(["counterparty", "intermediary"])
    is_not_irrelevant = df["relevance_scope"].astype(str) != "irrelevant"
    is_useful = df["is_useful"] == True  # noqa: E712
    df["is_counterparty_news"] = (is_counterparty_role & is_aligned & is_not_irrelevant & is_useful)
    is_sector_macro_scope = df["relevance_scope"].astype(str).isin(["sector", "macro", "macro_industry"])
    df["is_sector_macro_news"] = (is_sector_macro_scope & is_useful)
    df["is_context_relevant"] = (df["is_counterparty_news"] | df["is_sector_macro_news"])
    df["is_suspected_intraday_lookahead"] = detect_suspected_lookahead(df)
    return df


# ------------------------------------------------------------------------------
# Step 10a: online causal clustering with history replay
# ------------------------------------------------------------------------------
def daily_cluster_id(ticker: str, t: Any, article_id: int) -> str:
    """V2 id is f"{ticker}_causal_{YYYYMMDD}_{i}" (i = row index in the full
    per-ticker batch). Daily ids replace i by 'd<article_id>': unique per
    article and never equal to a V2.2 id (those end in digits only)."""
    head_date_str = pd.to_datetime(t).strftime('%Y%m%d') if pd.notna(t) else "unknown"
    return f"{ticker}_causal_{head_date_str}_d{int(article_id)}"


def cluster_ticker_with_history(tl: pd.DataFrame, ticker: str, embs: np.ndarray) -> pd.DataFrame:
    """run_online_causal_clustering_single_ticker (build_causal_clustering_v2_1.py:145-308)
    over a time-ordered timeline = history rows (already processed) + new rows.

    History rows are REPLAYED: they keep their stored cluster_id_causal and only
    update the active-cluster state (members, latest member, head). A stored
    cluster whose head is outside the loaded window is kept as a dead placeholder
    (its true head is > 36 h before every new row, so V2 could never join it).
    New rows run the original logic verbatim (lines 186-294); only the id of a new
    head differs (daily_cluster_id).

    tl columns: _dt, catalyst_type, source, _eligible, _is_new, article_id,
    cluster_id_causal / is_cluster_head_causal (history rows).
    Returns the feature columns for the new rows (index = tl index)."""
    n = len(tl)
    times = tl["_dt"].values
    catalysts = tl["catalyst_type"].tolist()
    sources = tl["source"].tolist()
    is_eligible_arr = tl["_eligible"].values.astype(bool)
    is_new = tl["_is_new"].values.astype(bool)
    hist_cid = tl["cluster_id_causal"].tolist() if "cluster_id_causal" in tl.columns else [None] * n
    hist_head = tl["is_cluster_head_causal"].tolist() if "is_cluster_head_causal" in tl.columns else [False] * n
    aids = tl["article_id"].tolist()

    out: Dict[str, List[Any]] = {k: [] for k in (
        "cluster_id_causal", "cluster_size_causal", "log_cluster_size_causal", "is_cluster_head_causal",
        "minutes_since_first_article", "herfindahl_media_index_causal",
        "news_velocity_30m_eligible", "news_velocity_60m_eligible", "news_velocity_30m_raw", "news_velocity_60m_raw")}
    out_idx: List[Any] = []

    active_clusters: List[Dict[str, Any]] = []
    by_id: Dict[str, Dict[str, Any]] = {}

    for i in range(n):
        t_i = times[i]
        emb_i = embs[i]
        cat_i = catalysts[i]
        fam_i = get_catalyst_family(cat_i)
        src_i = sources[i]
        member = {"idx": i, "time": t_i, "source": src_i, "emb": emb_i}

        if not is_new[i]:
            cid = hist_cid[i]
            cl = by_id.get(cid)
            if cl is None:
                cl = {"cluster_id": cid, "head_idx": i, "head_time": t_i, "head_emb": emb_i,
                      "family": fam_i, "members": [member], "dead": not bool(hist_head[i])}
                by_id[cid] = cl
                active_clusters.append(cl)
            else:
                cl["members"].append(member)
            continue

        # ---- new row: build_causal_clustering_v2_1.py:193-217 (velocities) ----
        c30_elig = c60_elig = c30_raw = c60_raw = 0
        for j in range(i - 1, -1, -1):
            diff_m = (t_i - times[j]) / np.timedelta64(1, "m")
            if diff_m < 0:
                continue
            if diff_m <= 30.0:
                c30_raw += 1
                if is_eligible_arr[j]:
                    c30_elig += 1
            if diff_m <= 60.0:
                c60_raw += 1
                if is_eligible_arr[j]:
                    c60_elig += 1
            if diff_m > 60.0:
                break

        # ---- :219-247 (scan active clusters) ----
        best_sim = -1.0
        best_cluster_idx = -1
        for c_idx, cluster in enumerate(active_clusters):
            if cluster.get("dead"):
                continue
            head_time = cluster["head_time"]
            delta_from_head = (t_i - head_time) / np.timedelta64(1, "h")
            if delta_from_head > MAX_CLUSTER_LIFESPAN_HOURS or delta_from_head < 0:
                continue
            latest_time = cluster["members"][-1]["time"]
            delta_from_latest = (t_i - latest_time) / np.timedelta64(1, "h")
            if delta_from_latest > MAX_CLUSTER_LIFESPAN_HOURS or delta_from_latest < 0:
                continue
            fam_cluster = cluster["family"]
            if USE_FAMILY_RULE_V2_3 and fam_i != fam_cluster:      # V2.3: rule off
                if fam_i == "market_noise" or fam_cluster == "market_noise":
                    continue
                if fam_i in ("financial_results", "capital_structure") or fam_cluster in ("financial_results", "capital_structure"):
                    continue
            sim_head = float(np.dot(emb_i, cluster["head_emb"]))
            sim_latest = float(np.dot(emb_i, cluster["members"][-1]["emb"]))
            sim_cluster = max(sim_head, sim_latest)
            if sim_cluster >= COSINE_THRESHOLD_V2_3 and sim_cluster > best_sim:
                best_sim = sim_cluster
                best_cluster_idx = c_idx

        # ---- :250-294 (assign) ----
        if best_cluster_idx >= 0:
            target = active_clusters[best_cluster_idx]
            target["members"].append(member)
            head_time = target["head_time"]
            c_size = len(target["members"])
            cid, size, head = target["cluster_id"], c_size, False
            hhi = calculate_hhi([m["source"] for m in target["members"]])
            mins = max(float((t_i - head_time) / np.timedelta64(1, "m")), 0.0)
        else:
            cid = daily_cluster_id(ticker, t_i, aids[i])
            new_cluster = {"cluster_id": cid, "head_idx": i, "head_time": t_i, "head_emb": emb_i,
                           "family": fam_i, "members": [member]}
            active_clusters.append(new_cluster)
            by_id[cid] = new_cluster
            size, head, hhi, mins = 1, True, 1.0, 0.0

        out_idx.append(tl.index[i])
        out["cluster_id_causal"].append(cid)
        out["cluster_size_causal"].append(size)
        out["log_cluster_size_causal"].append(float(np.log1p(size)))
        out["is_cluster_head_causal"].append(head)
        out["minutes_since_first_article"].append(mins)
        out["herfindahl_media_index_causal"].append(hhi)
        out["news_velocity_30m_eligible"].append(c30_elig)
        out["news_velocity_60m_eligible"].append(c60_elig)
        out["news_velocity_30m_raw"].append(c30_raw)
        out["news_velocity_60m_raw"].append(c60_raw)

    return pd.DataFrame(out, index=out_idx)


# ------------------------------------------------------------------------------
# Step 10b: media attention for one (ticker, trade_date)
# ------------------------------------------------------------------------------
def prev_trading_day(d: date) -> date:
    """Previous exchange session. V2 used the previous date observed in the data
    (build_media_attention_v2_1.py:72-81); over 2020-01-02..2026-09-25 that set
    equals this calendar (1,678/1,678 days), so the calendar is used."""
    p = d - timedelta(days=1)
    while not is_trading_day(p):
        p -= timedelta(days=1)
    return p


def media_rows_for(ticker_df: pd.DataFrame, ticker: str, d_str: str) -> List[Dict[str, Any]]:
    """Vendored from build_media_attention_v2_1.py:89-250 for one (ticker, d).
    ticker_df: all rows of the ticker (history + new) with _dt and the V2.1 flags."""
    prev_date = prev_trading_day(datetime.strptime(d_str, "%Y-%m-%d").date())
    comp_df = ticker_df[ticker_df["is_company_subject"] == True]  # noqa: E712
    comp_times = comp_df["_dt"].values
    comp_useful = comp_df["is_useful"].values
    comp_sources = comp_df["source"].values
    comp_cats = comp_df["catalyst_type"].tolist()
    comp_csizes = comp_df["cluster_size_causal"].values
    comp_mins_head = comp_df["minutes_since_first_article"].values
    comp_vel30 = comp_df["news_velocity_30m_eligible"].values
    comp_vel60 = comp_df["news_velocity_60m_eligible"].values
    cp_times = ticker_df[ticker_df["is_counterparty_news"] == True]["_dt"].values  # noqa: E712
    sec_times = ticker_df[(ticker_df["is_sector_macro_news"] == True) & (ticker_df["is_useful"] == True)]["_dt"].values  # noqa: E712
    ctx_times = ticker_df[ticker_df["is_context_relevant"] == True]["_dt"].values  # noqa: E712

    t_start = np.datetime64(pd.Timestamp(f"{prev_date.strftime('%Y-%m-%d')} 14:15:00"))
    records = []
    for regime, cutoff in (("pre_market_ato", "08:45:00"), ("intraday_atc", "14:15:00")):
        t_cut = np.datetime64(pd.Timestamp(f"{d_str} {cutoff}"))
        m_comp = (comp_times > t_start) & (comp_times <= t_cut)
        n_comp = int(m_comp.sum())
        n_cp = int(((cp_times > t_start) & (cp_times <= t_cut)).sum())
        n_sec = int(((sec_times > t_start) & (sec_times <= t_cut)).sum())
        total_ctx = int(((ctx_times > t_start) & (ctx_times <= t_cut)).sum())
        if not (n_comp > 0 or total_ctx > 0):
            continue
        if n_comp > 0:
            w = np.where(m_comp)[0]
            useful = int((m_comp & (comp_useful == True)).sum())  # noqa: E712
            noise = n_comp - useful
            srcs = [comp_sources[i] for i in w]
            cats = [comp_cats[i] for i in w]
            u_ratio = round(float(useful / n_comp), 4)
            u_src = len(set(srcs))
            hhi = round(calculate_hhi(srcs), 4)
            max_csize = int(max(comp_csizes[i] for i in w))
            max_mins = float(max(comp_mins_head[i] for i in w))
            v30 = int(sum(comp_vel30[i] for i in w))
            v60 = int(sum(comp_vel60[i] for i in w))
            has_earn = int(any(c == "earnings_release" for c in cats))
            has_corp = int(any(c in ("dividend_issuance", "ownership_change", "equity_issuance") for c in cats))
            has_debt = int(any(c in ("debt_issuance", "debt_redemption") for c in cats))
        else:
            useful = noise = u_src = max_csize = v30 = v60 = has_earn = has_corp = has_debt = 0
            u_ratio, hhi, max_mins = 0.0, 1.0, 0.0
        records.append({
            "ticker": ticker, "trade_date": d_str, "decision_regime": regime,
            "cutoff_timestamp": f"{d_str} {cutoff}",
            "window_start_timestamp": f"{prev_date.strftime('%Y-%m-%d')} 14:15:00",
            "company_news_volume_total": n_comp, "company_news_volume_useful": useful,
            "company_news_volume_noise": noise, "useful_news_ratio": u_ratio,
            "counterparty_news_volume": n_cp, "sector_macro_context_volume": n_sec,
            "total_context_volume": total_ctx, "unique_sources_count": u_src, "media_source_hhi": hhi,
            "max_cluster_size_so_far": max_csize, "max_minutes_since_first_article": max_mins,
            "news_velocity_30m_sum": v30, "news_velocity_60m_sum": v60,
            "has_earnings_news": has_earn, "has_corporate_action": has_corp, "has_debt_news": has_debt,
        })
    return records


# ------------------------------------------------------------------------------
# Step 12a: relabel rules
# ------------------------------------------------------------------------------
RELABEL_TEXT_COLS = ["title", "sum_event_vi", "catalyst_type", "growth_direction"]


def relabel(df: pd.DataFrame) -> pd.DataFrame:
    """apply_label_fixes_v2_2.apply_rules, run on pyarrow-backed strings.
    The frozen V2.2 was built with string[pyarrow] columns, so pandas evaluated the
    rule regexes with RE2, whose \\b is ASCII-only (e.g. r'\\bđăng ký bán' never matches
    after a space). Re-running on python strings gives rule_4 = 251 instead of the
    logged 105 (PROCESS_LOG #5). With string[pyarrow] the full canonical reproduces
    V2.2 exactly (489/126/105/38, 0 diffs). Only the 3 output columns are taken."""
    tmp = df.copy()
    for c in RELABEL_TEXT_COLS:
        tmp[c] = tmp[c].astype("string[pyarrow]")
    res, _ = apply_rules(tmp)
    out = df.copy()
    for c in ("catalyst_type_fixed", "growth_direction_fixed", "relabel_rule_flags"):
        out[c] = res[c].values
    return out


# ------------------------------------------------------------------------------
# Step 12b: adjudication apply
# ------------------------------------------------------------------------------
def adjudication_candidates(df: pd.DataFrame) -> pd.DataFrame:
    """Rebuilds the per-candidate rows of apply_adjudication_v2_2.merge_candidate_records
    (:116-148) from adj_raw_json. adj_raw_json = the V2.2 result record
    {"article_id","key_A","key_B","adjudication":{field:{verdict,...}}}, optionally with
    "<field>_A"/"<field>_B" (the A/B values shown in the prompt). If the A/B values are
    absent, the side keyed 'v2' takes the row's own V2 value after F4 (what
    candidates.parquet held) and the 'v1' side is empty (daily rows have no V1)."""
    rows = []
    for _, r in df.iterrows():
        raw = r.get("adj_raw_json")
        if raw is None or raw is pd.NA or (isinstance(raw, float) and np.isnan(raw)) or raw == "":
            continue
        rec = json.loads(raw) if isinstance(raw, str) else dict(raw)
        adj = rec.get("adjudication") or {}
        if not adj:
            continue
        key_a = rec.get("key_A", "v2")
        key_b = rec.get("key_B", "v1")
        row_data = {"article_id": int(r["article_id"]), "ticker": r["ticker"], "publish_time": r["publish_time"]}
        for col in FIELDS:
            base, short = FIELD_BASE[col], FIELD_SHORT[col]
            vals = {}
            for side, key in (("A", key_a), ("B", key_b)):
                if f"{col}_{side}" in rec:
                    vals[side] = rec[f"{col}_{side}"]
                else:
                    vals[side] = r[col] if key == "v2" else None
            final_val, _verdict, src, mask = merge_single_field(col, adj.get(col, {}), vals["A"], vals["B"], key_a, key_b)
            row_data[f"feat_{base}_adj"] = final_val
            row_data[f"mask_{short}_adj"] = mask
            row_data[f"adj_source_{short}"] = src
        rows.append(row_data)
    cols = ["article_id", "ticker", "publish_time"] + [c for col in FIELDS for c in (
        f"feat_{FIELD_BASE[col]}_adj", f"mask_{FIELD_SHORT[col]}_adj", f"adj_source_{FIELD_SHORT[col]}")]
    return pd.DataFrame(rows, columns=cols)


def apply_adjudication(df: pd.DataFrame, ohlc_clean: pd.DataFrame) -> pd.DataFrame:
    """apply_adjudication_v2_2: F4 on _adj (apply_f4_rules_adj) then apply_to_dataset;
    rows without adj_raw_json get 'not_adjudicated' (= V2.2 non-candidates)."""
    cand = adjudication_candidates(df)
    if len(cand):
        cand, _ = apply_f4_rules_adj(cand.reset_index(drop=True), ohlc_clean)
    else:
        cand["adj_sanity_flags"] = pd.Series(dtype="string")
    return apply_to_dataset(df, cand)
