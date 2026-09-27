import glob
import os
from collections import defaultdict

counts = defaultdict(lambda: defaultdict(int))
for p in glob.glob("data/raw/pdf/**/*.pdf", recursive=True):
    parts = os.path.normpath(p).split(os.sep)
    # data/raw/pdf/<YEAR>/<Q>/<TICKER>/<hash>.pdf
    if len(parts) >= 6:
        year = parts[3]
        ticker = parts[5]
        counts[ticker][year] += 1

print(f"Total tickers with files: {len(counts)}")
for t in sorted(counts.keys()):
    years = sorted(counts[t].keys())
    total = sum(counts[t].values())
    year_str = ", ".join(f"{y}:{counts[t][y]}" for y in years)
    print(f"{t:5}: total={total:2d} | years={years[0]}-{years[-1]} | {year_str}")
