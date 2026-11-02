"""Head 1 live model may not see target-derived or after-14:45 columns (CLAUDE.md "Leakage guardrails").
Checks the MHQc_live manifest: feature names, the lagged order-book token table and the frozen train table."""
import json
import os
import re

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
CANDIDATES = [  # from Training_model/tests and from Final_Capstone/03_model/tests
    os.path.join(HERE, "..", "..", "New_method_training", "Seperate_task", "models", "MHQc_live", "manifest.json"),
    os.path.join(HERE, "..", "weights", "MHQc_live", "manifest.json"),
]
FORBIDDEN = re.compile(r"^(label_|excess_|raw_|gt_|audit_|esg\.|bctc\.)|^(forward_return_5d|sigma_idio60|explanation_vi|kich_ban|"
                       r"nguoc_kich_ban|head1_mask|head2_mask|label_end_date)$")
TOKENS_OB_LAG1 = "d0c512b1d4ecb149d57840533cf02640f1ebaeebcccff58bd5974f63ce66dc6b"  # token_features_v3_oblag1
TABLE_V4_4 = "d1d3f1b74ca66dd8dea50e0b939a5b2372b6b3928a8a163b409aafa727341167"


@pytest.fixture(scope="module")
def manifest():
    for p in CANDIDATES:
        if os.path.exists(p):
            return json.load(open(p, encoding="utf-8"))
    pytest.skip("MHQc_live manifest not found")


def test_no_forbidden_feature(manifest):
    bad = [f for f in manifest["features"] if FORBIDDEN.search(f.split(".", 1)[-1]) or FORBIDDEN.search(f)]
    assert not bad, bad
    assert len(manifest["features"]) == 65


def test_order_book_tokens_are_lagged(manifest):
    assert manifest["tokens_sha256"] == TOKENS_OB_LAG1


def test_frozen_train_table(manifest):
    assert manifest["table_sha256"] == TABLE_V4_4
