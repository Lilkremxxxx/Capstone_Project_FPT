# Evaluate finstar_gt.ground_truth_v7 (pulled to db_ground_truth_v7.parquet). Read-only; writes eval_v7.json.
import json, re, collections, pandas as pd, numpy as np
B = "D:/Learning/FPT/Semester 9/AI Capstone/ground_truth_verify/Data_GroundTruth_v7_bang"
g = pd.read_parquet("db_ground_truth_v7.parquet")
v6 = pd.read_parquet(f"{B}/data/snapshot_20261018/ground_truth_v6.parquet",
                     columns=["sample_id", "ticker", "date", "split", "label_direction", "excess_return_5d"])
NUM = re.compile(r"\d+(?:[.,/]\d+)*")
SECS = ["Luận điểm chính:", "Bằng chứng:", "Bối cảnh:", "Yếu tố ngược chiều:", "Kết luận:"]
R = {}

# 1. parity with v6 and with the minipc report
m = g.merge(v6, on="sample_id", how="outer", suffixes=("", "_v6"), indicator=True)
R["rows"], R["unique"] = len(g), int(g.sample_id.nunique())
R["join_v6"] = m["_merge"].value_counts().to_dict()
R["mismatch_v6"] = {c: int((m[c] != m[c + "_v6"]).sum()) for c in ("ticker", "split", "label_direction")}
R["mismatch_v6"]["date"] = int((m["date"].dt.normalize() != pd.to_datetime(m["date_v6"]).dt.normalize()).sum())
R["source"] = g.explanation_source.value_counts().to_dict()
R["audit_ok"] = round(float(g.audit_ok.mean()), 5)
R["audit_failed"] = g.loc[~g.audit_ok, "audit_failed"].value_counts().to_dict()
R["audit_fail_by_source"] = g.loc[~g.audit_ok, "explanation_source"].value_counts().to_dict()
R["n_words"] = g.n_words.describe(percentiles=[.01, .05, .5, .95, .99]).round(1).to_dict()
R["nguoc"] = int(g.nguoc_kich_ban.sum())
R["nguoc_by_label"] = g.groupby("label_direction").nguoc_kich_ban.mean().round(4).to_dict()
R["src_by_split"] = pd.crosstab(g.split, g.explanation_source).to_dict()
R["src_by_label"] = pd.crosstab(g.label_direction, g.explanation_source).to_dict()
R["raw_differs_from_target"] = g.groupby("explanation_source").apply(lambda d: int((d.l2_raw_vi != d.explanation_vi).sum())).to_dict()

# 2. input consistency: l2_input_json (what the LLM saw) vs selected_facts_json (selector output kept in the row)
inp = g.l2_input_json.map(json.loads)
sel = g.selected_facts_json.map(json.loads)
def same(i, s):
    if len(i) != len(s): return False
    return all(a["chieu"] == (b["direction"] or "trung tính") and a["du_kien"].lower().startswith(b["phrase_vi"].rstrip(".").lower()[:40]) for a, b in zip(i, s))
ok = [same(i, s) for i, s in zip(inp, sel)]
R["input_eq_selected"] = int(sum(ok)); R["input_ne_selected_ids"] = g.sample_id[~np.array(ok)].head(10).tolist()
R["n_facts"] = inp.map(len).value_counts().sort_index().to_dict()
R["chieu_values"] = collections.Counter(f["chieu"] for i in inp for f in i)
# vs requests regenerated today from DB (v7_bang)
rq = pd.read_parquet(f"{B}/data/work/l2_full/l2_requests.parquet").set_index("sample_id")
txt = lambda L: [f["du_kien"] for f in L]
reg = rq.loc[g.sample_id, "du_kien_json"].map(lambda s: txt(json.loads(s))).values
diff = [a != b for a, b in zip(inp.map(txt), reg)]
R["input_ne_today_regen"] = int(sum(diff)); R["input_ne_today_regen_ids"] = g.sample_id[np.array(diff)].head(20).tolist()
R["kich_ban_ne_regen"] = int((rq.loc[g.sample_id, "kich_ban"].values != g.kich_ban.values).sum())
R["nguoc_ne_regen"] = int((rq.loc[g.sample_id, "nguoc_kich_ban"].astype(bool).values != g.nguoc_kich_ban.values).sum())

# 3. strict grounding: numbers in the target must be in the facts, the scenario, the session date, or "5"
facts_txt = inp.map(lambda L: " ".join(f["du_kien"] for f in L))
phien = g.date.dt.strftime("%d/%m/%Y")
extra = []
for e, f, k, p in zip(g.explanation_vi, facts_txt, g.kich_ban, phien):
    extra.append(sorted(set(NUM.findall(e)) - set(NUM.findall(f)) - set(NUM.findall(k)) - set(NUM.findall(p)) - {"5"}))
g["extra_nums"] = extra
R["ungrounded_rows"] = g.assign(b=g.extra_nums.map(bool)).groupby("explanation_source").b.sum().astype(int).to_dict()
R["ungrounded_rows_audit_ok"] = int(g[g.audit_ok].extra_nums.map(bool).sum())
R["ungrounded_top"] = collections.Counter(x for L in g.extra_nums for x in L).most_common(15)

# 4. template-like writing
def sec(e, name):
    i = e.find(name)
    if i < 0: return ""
    j = min([e.find(s, i + 1) for s in SECS if e.find(s, i + 1) > i] or [len(e)])
    return e[i + len(name):j].strip()
mask = lambda s: re.sub(r"\d+(?:[.,/]\d+)*", "#", s)
for name in SECS:
    col = g.explanation_vi.map(lambda e: mask(sec(e, name)))
    R[f"dup_{name}"] = int(col.duplicated(keep=False).sum())
R["dup_full_text"] = int(g.explanation_vi.duplicated(keep=False).sum())
concl = g.explanation_vi.map(lambda e: mask(sec(e, "Kết luận:")))
R["top_conclusions"] = concl.value_counts().head(5).to_dict()
first_clause = g.explanation_vi.map(lambda e: sec(e, "Kết luận:").split(";")[0].split(",")[0])
R["conclusion_openers_top"] = first_clause.value_counts().head(8).to_dict()
R["admit_sentence_rows"] = int(g.explanation_vi.str.contains("Tín hiệu tại thời điểm dự báo phần lớn ngược với kịch bản này", regex=False).sum())

# 5. label-free input
R["facts_reveal_label"] = int(facts_txt.str.contains(r"DỰ BÁO|TĂNG GIÁ|GIẢM GIÁ|ĐI NGANG|kịch bản này", regex=True).sum())

# 6. future dates in facts / target (point-in-time)
DMY = re.compile(r"(?<![\d/])(\d{1,2})/(\d{1,2})/(\d{4})(?![\d/])"); MY = re.compile(r"(?<![\d/])(\d{1,2})/(\d{4})(?![\d/])")
def future(t, d):
    for a, b, c in DMY.findall(t):
        try:
            if pd.Timestamp(int(c), int(b), int(a)) > d: return True
        except ValueError: pass
    for b, c in MY.findall(t):
        if 1 <= int(b) <= 12 and (int(c), int(b)) > (d.year, d.month): return True
    return False
R["future_date_in_facts"] = int(sum(future(t, d) for t, d in zip(facts_txt, g.date)))
R["future_date_in_target"] = int(sum(future(t, d) for t, d in zip(g.explanation_vi, g.date)))

# 7. do the sections use facts in the right direction? (UP/DOWN only; facts traced by numbers unique to them)
TRIV = {str(i) for i in range(11)}
stat = collections.Counter()
for e, L, lab, ng in zip(g.explanation_vi, inp, g.label_direction, g.nguoc_kich_ban):
    if lab == -1: continue
    want = "+" if lab == 1 else "-"
    nums = [set(NUM.findall(f["du_kien"])) - TRIV for f in L]
    sup = set(NUM.findall(sec(e, "Luận điểm chính:") + " " + sec(e, "Bằng chứng:")))
    con = set(NUM.findall(sec(e, "Yếu tố ngược chiều:")))
    for k, f in enumerate(L):
        uniq = nums[k] - set().union(*[nums[j] for j in range(len(L)) if j != k])
        if not uniq or f["chieu"] not in "+-": continue
        tag = "nguoc" if ng else "thuan"
        if uniq & sup:
            stat[f"{tag}_support_cites"] += 1; stat[f"{tag}_support_cites_against"] += f["chieu"] != want
        if uniq & con:
            stat[f"{tag}_counter_cites"] += 1; stat[f"{tag}_counter_cites_aligned"] += f["chieu"] == want
        if uniq & sup and uniq & con: stat[f"{tag}_same_fact_both_sides"] += 1
R["direction_use"] = dict(stat)

# 8. does the majority direction of the six facts track the label? (UP/DOWN rows)
bal = inp.map(lambda L: sum(f["chieu"] == "+" for f in L) - sum(f["chieu"] == "-" for f in L))
ud = (g.label_direction >= 0) & (bal != 0)
R["majority_sign_acc"] = g[ud].assign(hit=((bal[ud] > 0).astype(int) == g.label_direction[ud])).groupby("split").hit.mean().round(3).to_dict()
R["mean_balance_by_label"] = bal.groupby(g.label_direction).mean().round(3).to_dict()

json.dump(R, open("eval_v7.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
g[["sample_id", "explanation_source", "audit_ok", "extra_nums"]].to_parquet("eval_rows.parquet", index=False)
print(json.dumps(R, ensure_ascii=False, indent=1, default=str))
