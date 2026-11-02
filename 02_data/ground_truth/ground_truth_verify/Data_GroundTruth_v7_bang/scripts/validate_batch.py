import json
import re
import sys
import os

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

NUM = re.compile(r"\d+(?:[.,/]\d+)*")
PARTS = ["Luận điểm chính:", "Bằng chứng:", "Bối cảnh:", "Yếu tố ngược chiều:", "Kết luận:"]
FORBIDDEN = ["sẽ tăng", "sẽ giảm", "chắc chắn", "đảm bảo", "do tin", "chốt lời", "kỳ vọng", "thoái vốn", "đầu cơ", "bắt đáy"]

def audit_file(batch_name):
    req_file = os.path.join("data/work/l2_agy/r1/requests", batch_name)
    out_file = os.path.join("data/work/l2_agy/r1/out", batch_name)
    if not os.path.exists(out_file):
        print(f"{batch_name}: not found")
        return False
    try:
        req = json.load(open(req_file, encoding="utf-8"))
        out = json.load(open(out_file, encoding="utf-8"))
    except Exception as e:
        print(f"{batch_name} json load error: {e}")
        return False
    
    if len(req) != len(out):
        print(f"{batch_name} len mismatch: {len(req)} != {len(out)}")
        return False
    
    all_ok = True
    for i, (q, r) in enumerate(zip(req, out)):
        if q["sample_id"] != r["sample_id"]:
            print(f"{batch_name} sample_id mismatch at {i}: {q['sample_id']} != {r['sample_id']}")
            all_ok = False
        t = r.get("giai_thich", "").strip()
        # C1 structure
        pos = [t.find(p) for p in PARTS]
        c1 = t.startswith("[DỰ BÁO 5 PHIÊN:") and all(p >= 0 for p in pos) and pos == sorted(pos)
        # C2 header
        kb = q["kich_ban"]
        lab_str = "TĂNG GIÁ" if "TĂNG GIÁ" in kb else ("GIẢM GIÁ" if "GIẢM GIÁ" in kb else "ĐI NGANG")
        c2 = f"[DỰ BÁO 5 PHIÊN: {lab_str}]" in t
        # C3 numbers
        facts_text = " ".join(f["du_kien"] for f in q["du_kien"])
        allowed = set(NUM.findall(facts_text)) | set(NUM.findall(q["phien"])) | set(NUM.findall(q["kich_ban"])) | {"5"}
        extra = sorted(set(NUM.findall(t)) - allowed)
        c3 = not extra
        # C5 forbidden
        bad = []
        for w in FORBIDDEN:
            if w in t.lower() and w not in facts_text.lower():
                bad.append(w)
        c5 = not bad
        # C6 length
        n_words = len(t.split())
        c6 = 100 <= n_words <= 280
        # C7 honesty
        concl = t.split("Kết luận:")[-1].strip()
        against = q.get("nguoc_kich_ban", False)
        c7 = (not against) or concl.startswith("Tín hiệu tại thời điểm dự báo phần lớn ngược với kịch bản này")
        
        if not (c1 and c2 and c3 and c5 and c6 and c7):
            print(f"{batch_name} sample {q['sample_id']} FAILED: c1={c1}, c2={c2}, c3={c3} (extra={extra}), c5={c5} (bad={bad}), c6={c6} (words={n_words}), c7={c7}")
            all_ok = False
    if all_ok:
        print(f"{batch_name}: ALL PASSED")
    return all_ok

if __name__ == "__main__":
    if len(sys.argv) > 1:
        for b in sys.argv[1:]:
            audit_file(b)
    else:
        audit_file("batch_0000.json")
