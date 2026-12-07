"""Prompt chung cho các hướng có head 2 (T1, T2, T3b): fact_sheet [DECISION] kịch bản -> lời giải thích."""
DECISION = "<|box_start|>"  # special token có sẵn của Qwen2.5 (dành cho model thị giác) nên không phải thêm token / resize embedding


def kich_ban_line(kich_ban):
    return f"Kịch bản: {kich_ban}\n"


def encode(tok, fact_sheets, kich_bans=None, explanations=None):
    """Mỗi mẫu: ids = fact sheet + [DECISION] (+ kịch bản) (+ lời giải thích + eos), dec_pos, tgt_start.

    Kịch bản / lời giải thích là None (hoặc NaN) thì bỏ phần đó. Không có lời giải thích thì tgt_start = len(ids):
    head 1 vẫn học, head 2 bỏ qua. Khi sinh: truyền kịch bản theo nhãn dự báo, explanations=None.
    """
    def clean(xs):
        if xs is not None:
            cleaned = []
            for x in xs:
                if isinstance(x, str):
                    cleaned.append(x)
                else:
                    cleaned.append(None)
            return cleaned
        else:
            return [None] * len(fact_sheets)

    dec, eos = tok.convert_tokens_to_ids(DECISION), tok.eos_token_id
    kbs, exps = clean(kich_bans), clean(explanations)
    pre = tok([f + "\n" for f in fact_sheets], add_special_tokens=False)["input_ids"]
    kb_lines = []
    for k in kbs:
        if k:
            kb_lines.append(kich_ban_line(k))
        else:
            kb_lines.append("")
    kb_ids = tok(kb_lines, add_special_tokens=False)["input_ids"]
    tgt = tok([e or "" for e in exps], add_special_tokens=False)["input_ids"]
    out = []
    for p, k, e, t in zip(pre, kb_ids, exps, tgt):
        ids = p + [dec] + k
        start = len(ids)
        if e is not None:
            ids = ids + t + [eos]
        out.append({"ids": ids, "dec_pos": len(p), "tgt_start": start})
    return out
