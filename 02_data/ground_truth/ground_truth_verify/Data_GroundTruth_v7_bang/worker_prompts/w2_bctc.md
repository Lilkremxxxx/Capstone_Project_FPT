Your files: scripts/v7_feat_bctc.py, tests/test_v7_bctc.py, data/work/feat_bctc.parquet, data/work/bctc_filings_v7.parquet, reports/_log_v7_bctc.md.
RESUME: you (or another worker) started this task and stopped midway. scripts/v7_feat_bctc.py already contains some hist_* code. Read the whole file first, keep what is correct, finish what is missing, regenerate the outputs.
Phrase/selection fixes: margin and ratio changes in "điểm %" ("Biên lợi nhuận gộp 4 quý giảm 0,1 điểm % so với quý trước"); do not emit trivial facts (salience < 0.5) unless the sample would otherwise have no BCTC fact; capitalised phrases.
HISTORY (new facts, prefix hist_), using only filings with available_at <= prediction time:
1. Records: NPAT / revenue highest or lowest of all earlier filings of the ticker ("LNST quý cao nhất kể từ Q2/2021" or "cao nhất trong 18 quý có dữ liệu").
2. Turning points: first loss after N profitable quarters, first YoY decline after N quarters of growth (and the reverse).
3. YoY vs its own range: current NPAT YoY vs min/max of the ticker's last 8 filings.
4. Earnings-reaction precedents: for the ticker's past filings, the 5-session excess after the filing became available (excess_return_5d of the first session >= available_at, from work("skeleton")), only when known at t: count, beats/lags, median, most recent ("Ở 6 lần công bố BCTC trước, cổ phiếu vượt thị trường 4 lần trong 5 phiên sau").
