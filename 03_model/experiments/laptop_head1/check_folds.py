"""Check that bakeoff.fold_split gives the SAME sample_id sets as the team's finstar_train/data.py::select_rows
(reference copy passed as argv[1], loaded by path, not part of this package), and write fold_manifest.csv
(fold, part, n, sha256 of the sorted sample_id list joined by newlines).

select_rows is called unchanged; pandas.read_parquet is wrapped so the table is read with split != 'test' (test rows
are never loaded).

    python check_folds.py /path/to/minipc_finstar_train/data.py
"""
import hashlib
import importlib.util
import os
import sys

import pandas as pd

import bakeoff as B

os.environ["FINSTAR_PARQUET"] = str(B.PARQUET)
_read = pd.read_parquet


def read_no_test(path, *a, **kw):
    if os.path.abspath(str(path)) == os.path.abspath(str(B.PARQUET)):
        kw["filters"] = B.NO_TEST
        cols = kw.get("columns")
        if cols is not None and "split" not in cols:
            kw["columns"] = list(cols) + ["split"]
    return _read(path, *a, **kw)


pd.read_parquet = read_no_test
spec = importlib.util.spec_from_file_location("ref_data", sys.argv[1])
ref = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ref)
assert os.path.abspath(ref.PARQUET) == os.path.abspath(str(B.PARQUET))

meta, _ = B.load_table()
sid = meta["sample_id"].to_numpy()
rows, ok_all = [], True
for fold in B.FOLDS:
    mine = dict(zip(("fit", "inner", "eval"), (set(sid[i]) for i in B.fold_split(meta, fold))))
    y = None if fold == "Fval" else int(fold[1:])
    for part, rpart in (("fit", "fit"), ("inner", "inner"), ("eval", "val")):
        r = ref.select_rows(rpart, fold=y)
        assert not (r["split"] == "test").any()
        theirs = set(r["sample_id"])
        same = mine[part] == theirs
        ok_all &= same
        ids = sorted(mine[part])
        rows.append({"fold": fold, "part": part, "n": len(ids),
                     "sha256_sorted_ids": hashlib.sha256("\n".join(ids).encode()).hexdigest(),
                     "select_rows_n": len(theirs), "identical_to_select_rows": same})
        print(f"{fold} {part}: mine {len(mine[part])}, select_rows {len(theirs)}, identical {same}"
              + ("" if same else f" (only mine {len(mine[part] - theirs)}, only theirs {len(theirs - mine[part])})"))
pd.DataFrame(rows).to_csv(B.OUT / "fold_manifest.csv", index=False)
print("ALL IDENTICAL" if ok_all else "MISMATCH")
