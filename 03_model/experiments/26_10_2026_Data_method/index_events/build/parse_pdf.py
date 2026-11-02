import re, glob, os, sys, csv, json, pathlib
RAW = str(pathlib.Path(__file__).resolve().parents[1] / "raw_hose")
sys.stdout.reconfigure(encoding="utf-8")
ROW = re.compile(r"^\s*(\d{1,3})\s+([A-Z][A-Z0-9]{2})\b")
NAME = re.compile(r"(?i)(VN\s?X\s?ALL\s?SHARE|VNX\s?50|VN\s?30|VN\s?100|VN\s?DIAMOND|VN\s?FIN\s?LEAD|VN\s?FIN\s?SELECT|VN\s?MID\s?CAP|VN\s?SMALL\s?CAP|VN\s?ALL\s?SHARE|VNSI|VNSHINE|VNMITECH|VNDIVIDEND|VN50\s?GROWTH|Sector Indices|VN[A-Z][a-z]+ \()")
TARGET = {"VN30", "VN100", "VNX50", "VNDIAMOND", "VNFINLEAD", "VNFINSELECT"}
def parse(path):
    secs, cur, last = {}, None, 0
    for line in open(path, encoding="utf-8", errors="replace"):
        m = ROW.match(line)
        if m:
            if cur and int(m.group(1)) <= last: cur = None  # numbering restarted: an unlabelled new table began
            if cur: secs.setdefault(cur, []).append(m.group(2)); last = int(m.group(1))
            continue
        if "%" in line or re.search(r"\d,\d{3}", line) or re.search(r"(?i)quy t|phien|chi s[o6d]", line):
            continue
        h = NAME.search(line)
        if h:
            n = re.sub(r"\s", "", h.group(1).upper())
            if n not in TARGET: cur = None; continue
            if re.search(r"(?i)\bd\s*ph", line): n += "_RESERVE"
            cur = n; last = 0; secs.setdefault(cur, [])
    return secs
if __name__ == "__main__":
    titles = {r[0]: (r[1], r[2]) for r in csv.reader(open(RAW + "/list.tsv", encoding="utf-8"), delimiter="\t")}
    out = {}
    for f in sorted(glob.glob(RAW + "/txt/*.txt")):
        nid = os.path.basename(f).split("_")[0]
        for k, v in parse(f).items():
            out.setdefault(nid, {}).setdefault(k, []).extend(v)
    for nid in sorted(out, key=lambda n: titles[n][0]):
        print(nid, titles[nid][0], titles[nid][1][:60], {k: len(v) for k, v in out[nid].items()})
    json.dump(out, open(RAW + "/parsed.json", "w", encoding="utf-8"), ensure_ascii=False)
