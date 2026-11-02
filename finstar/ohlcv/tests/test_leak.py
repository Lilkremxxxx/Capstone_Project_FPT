from pipeline import leak


def test_no_leak(raw, built, cfg):
    res = leak.check(raw, built, cfg)
    print(res)
    assert not res["fails"], res["fails"][:5]
    assert res["max_abs_diff"] <= cfg["checks"]["leak_tol"]
