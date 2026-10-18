"""Contract of data/ground_truth_v7_bang.parquet (built by scripts/15_v7_assemble.py)."""
import importlib
import json
import os
import re

import pandas as pd
import pytest

from common import ROOT, SNAP

PATH = os.path.join(ROOT, "data", "ground_truth_v7_bang.parquet")
NUM = re.compile(r"\d+(?:[.,/]\d+)*")


@pytest.fixture(scope="module")
def gt():
    if not os.path.exists(PATH):
        pytest.skip("run scripts/15_v7_assemble.py first")
    return pd.read_parquet(PATH)


def test_one_row_per_sample_and_labels_match_v6(gt):
    v6 = pd.read_parquet(os.path.join(SNAP, "ground_truth_v6.parquet"),
                         columns=["sample_id", "label_direction", "excess_return_5d", "split"])
    assert len(gt) == 79676 and gt["sample_id"].is_unique
    m = gt.merge(v6, on="sample_id", suffixes=("", "_v6"))
    assert len(m) == 79676
    for c in ("label_direction", "excess_return_5d", "split"):
        assert (m[c] == m[c + "_v6"]).all(), c


def test_masked_rows_carry_no_target(gt):
    off = gt[~gt["has_explanation"]]
    assert off["explanation_v7"].isna().all() and off["l2_writer"].isna().all()


def test_explained_rows_pass_every_check(gt):
    on = gt[gt["has_explanation"]]
    checks = [c for c in gt.columns if re.fullmatch(r"C\d_\w+", c)]
    assert len(checks) == 7 and on[checks].all().all()


def test_numbers_of_explanation_are_in_fact_sheet(gt):
    """Head 2 must never be taught a number its input does not contain (header '5' and scenario aside)."""
    on = gt[gt["has_explanation"]].sample(2000, random_state=0)
    for r in on.itertuples():
        allowed = set(NUM.findall(r.fact_sheet_vi)) | set(NUM.findall(r.kich_ban)) | {"5"}
        assert not set(NUM.findall(r.explanation_v7)) - allowed, r.sample_id


def test_fact_sheet_does_not_reveal_label(gt):
    assert not gt["fact_sheet_vi"].str.contains(r"DỰ BÁO|TĂNG GIÁ|GIẢM GIÁ|ĐI NGANG|kịch bản này", regex=True).any()


def test_fact_sheet_is_the_selector_output(gt):
    for r in gt.sample(500, random_state=1).itertuples():
        assert r.fact_sheet_vi.count("\n- (") == len(json.loads(r.selected_facts_json)), r.sample_id


def test_agy_round_trip(gt, tmp_path):
    """make -> worker writes out/ -> audit -> pack, with one malformed batch going back to the queue."""
    io = importlib.import_module("17_l2_agy_io")
    from common import WORK
    req = pd.read_parquet(os.path.join(WORK, "l2_full", "l2_requests.parquet"))
    lab = gt[["sample_id", "ticker", "split", "label_direction", "has_explanation"]]
    known = gt[gt["has_explanation"]].sample(20, random_state=2).set_index("sample_id")["explanation_v7"]
    rd = str(tmp_path / "r")
    io.make(rd, list(known.index), 5, ["worker1", "worker2"], req, lab)
    meta = pd.read_parquet(os.path.join(rd, "meta.parquet"))
    for b, g in meta.groupby("batch"):
        items = [{"sample_id": s, "giai_thich": known[s]} for s in g["sample_id"]]
        if b == "batch_0003.json":
            items = items[::-1]  # wrong order -> malformed
        json.dump(items, open(os.path.join(rd, "out", b), "w", encoding="utf-8"), ensure_ascii=False)
    res = io.audit(rd, req, lab)
    assert res["bad_batches"] == ["batch_0003.json"] and res["passed"] == 15 and res["failed_or_missing"] == 5
    path = str(tmp_path / "out.jsonl")
    assert io.pack(rd, "agy:test", path) == 15
    h = dict(zip(meta["sample_id"], meta["req_hash"]))
    assert all(json.loads(x)["req_hash"] == h[json.loads(x)["sample_id"]] for x in open(path, encoding="utf-8"))


def test_request_hash_separates_requests():
    """The assemble step keeps an explanation only when its request hash equals today's request."""
    h = importlib.import_module("16_l2_run_local").req_hash
    assert len({h("A", True, "[]"), h("A", False, "[]"), h("B", False, "[]"), h("A", False, "[1]")}) == 4
