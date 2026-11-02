"""SBV (Ngân hàng Nhà nước) policy-rate decisions 2019-2026: refinancing (tái cấp vốn) and rediscount (tái chiết khấu).

Why: finstar.macro_daily.policy_rate_refi only starts 2023-06-19 because the SBV portal API keeps the CURRENT
record only (cache fetched 2026-10-07 on the minipc: totalCount = 1, record "19-06-2023"). History comes from the
decisions below (collected 2026-10-17, sources per row). The 2026-10-07 cache also confirms no change after
2023-06-19 up to that date.
effective_session = first trading session on or after effective_date (conservative: the market may have known on
the signing date, never later than the effective date).
Output: data/work/sbv_policy_rate_events.parquet
"""
import os

import pandas as pd

from common import WORK, calendar

# decision, signed, effective, refi (prev -> new), rediscount (prev -> new), sources
DECISIONS = [
    # baseline level in force on 2020-01-01 (previous level not verified -> None)
    ("1870/QĐ-NHNN", "2019-09-13", "2019-09-16", (None, 6.0), (None, 4.0),
     "https://hethongphapluat.com/quyet-dinh-1870-qd-nhnn-52de6a245880b9cdde3f132415f5426d.html"),
    ("418/QĐ-NHNN", "2020-03-16", "2020-03-17", (6.0, 5.0), (4.0, 3.5),
     "https://hoatieu.vn/phap-luat/quyet-dinh-418-qd-nhnn-2020-ve-lai-suat-tai-cap-von-lai-suat-chiet-khau-196032 ; "
     "https://luatvietnam.vn/tin-van-ban-moi/tong-hop-cac-muc-lai-suat-ngan-hang-tu-17-3-2020-186-24256-article.html"),
    ("918/QĐ-NHNN", "2020-05-12", "2020-05-13", (5.0, 4.5), (3.5, 3.0),
     "https://luatvietnam.vn/tin-van-ban-moi/lai-suat-ngan-hang-186-25106-article.html ; "
     "https://english.luatvietnam.vn/decision-no-918-qd-nhnn-on-the-refinancing-interest-rate-re-discounting-interest-rate-overnight-lending-interest-ra-183413-doc1.html"),
    ("1728/QĐ-NHNN", "2020-09-30", "2020-10-01", (4.5, 4.0), (3.0, 2.5),
     "https://baodauthau.vn/ngan-hang-nha-nuoc-giam-lai-suat-dieu-hanh-tu-1102020-post96478.html"),
    ("1606/QĐ-NHNN", "2022-09-22", "2022-09-23", (4.0, 5.0), (2.5, 3.5),
     "https://plo.vn/ngan-hang-nha-nuoc-dieu-chinh-tang-nhieu-loai-lai-suat-post699795.html"),
    ("1809/QĐ-NHNN", "2022-10-24", "2022-10-25", (5.0, 6.0), (3.5, 4.5),
     "https://www.div.gov.vn/nhnn-tiep-tuc-tang-cac-muc-lai-suat-dieu-hanh ; "
     "https://hethongphapluat.com/quyet-dinh-1809-qd-nhnn-2c91cfc46ed7c30e095dabe08d06ad6a.html"),
    ("313/QĐ-NHNN", "2023-03-14", "2023-03-15", (6.0, 6.0), (4.5, 3.5),
     "https://acbs.com.vn/Files/Domains/ACBS/WFL-1585/230315041231-1015-1015000013.pdf"),
    ("574/QĐ-NHNN", "2023-03-31", "2023-04-03", (6.0, 5.5), (3.5, 3.5),
     "https://lsvn.vn/ngan-hang-nha-nuoc-dieu-chinh-giam-cac-muc-lai-suat-dieu-hanh-tu-ngay-03-4-2023-1680495115-a129105.html"),
    ("950/QĐ-NHNN", "2023-05-23", "2023-05-25", (5.5, 5.0), (3.5, 3.5),
     "https://luatvietnam.vn/tai-chinh/quyet-dinh-950-qd-nhnn-2023-giam-lai-suat-tai-cap-von-vay-qua-dem-tu-25-5-253281-d1.html ; "
     "https://baodauthau.vn/ngan-hang-nha-nuoc-tiep-tuc-ha-lai-suat-tu-ngay-255-post138789.html"),
    ("1123/QĐ-NHNN", "2023-06-16", "2023-06-19", (5.0, 4.5), (3.5, 3.0),
     "https://thuvienphapluat.vn/hoi-dap-phap-luat/ngan-hang-nha-nuoc-tiep-tuc-giam-lai-suat-dieu-hanh-tu-1962023-138005457.html ; "
     "SBV portal API (finstar.macro_events, cs3450482)"),
]


def build():
    cal = calendar()
    rows = []
    for dec, signed, eff, refi, redis, src in DECISIONS:
        for series, (prev, new) in (("refinancing", refi), ("rediscount", redis)):
            if prev == new:
                continue  # this decision did not change this rate
            e = pd.Timestamp(eff)
            later = cal[cal >= e] if e >= cal[0] else cal[:0]  # baseline before the sample window: no session
            rows.append({"series": series, "decision": dec, "signed_date": pd.Timestamp(signed).date(),
                         "effective_date": e.date(), "effective_session": later[0].date() if len(later) else None,
                         "prev_value": prev, "value": new, "change_pp": None if prev is None else round(new - prev, 2),
                         "direction": None if prev is None else ("tăng" if new > prev else "giảm"),
                         "is_baseline": prev is None, "source_url": src})
    df = pd.DataFrame(rows)
    # chain check: every decision starts from the previous level of the same series
    for s, g in df.sort_values("effective_date").groupby("series"):
        assert (g["prev_value"].iloc[1:].values.astype(float) == g["value"].iloc[:-1].values).all(), f"broken chain in {s}"
    df.to_parquet(os.path.join(WORK, "sbv_policy_rate_events.parquet"), index=False)
    return df


if __name__ == "__main__":
    print(build().drop(columns="source_url").to_string(index=False))
