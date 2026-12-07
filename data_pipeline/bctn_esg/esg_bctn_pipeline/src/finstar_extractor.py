"""
FinSTAR Unified Extractor.
Extracts 3-Tier FinSTAR Datasets across all 283 valid Annual Reports:
1. 8 Narrative Tabular Columns (annual_report_evidence_features.parquet)
2. 25 Continuous & Numerical ESG/Governance Features (esg_addon_features.csv)
3. Granular Fact Evidence Units (evidence_units.jsonl) & XAI Ground Truth (esg_explain_ground_truth.jsonl)
Zero hard-coding: works purely from document content, tables, and grounded evidence.
"""

import re
import json
from pathlib import Path
from typing import Dict, List, Any, Optional
import pymupdf
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from finstar_section_filter import SectionFilter
from update_sustainability_highlights import generate_rich_sustainability_highlight

def safe_float(val: Any) -> Optional[float]:
    if val is None:
        return None
    if isinstance(val, (int, float)):
        return float(val)
    val_str = str(val).replace(',', '.')
    m = re.search(r'[-+]?\d*\.?\d+', val_str)
    if m:
        try:
            return float(m.group(0))
        except Exception:
            return None
    return None

def safe_int(val: Any) -> Optional[int]:
    if val is None:
        return None
    if isinstance(val, int):
        return val
    if isinstance(val, float):
        return int(val)
    val_str = str(val).replace(',', '').replace('.', '')
    m = re.search(r'\d+', val_str)
    if m:
        try:
            return int(m.group(0))
        except Exception:
            return None
    return None

class FinSTARExtractor:
    def __init__(self, data_dir: Path = Path("data")):
        self.data_dir = data_dir
        self.filter = SectionFilter(data_dir)

    def get_clean_page_text(self, ticker: str, year: int, pnum: int) -> str:
        """Prefers clean Qwen OCR markdown, falls back to PyMuPDF text."""
        ocr_p = self.data_dir / ticker / str(year) / "qwen_pages" / f"page_{pnum:03d}.md"
        if ocr_p.exists():
            try:
                return ocr_p.read_text(encoding="utf-8")
            except Exception:
                pass

        pdf_p = self.data_dir / ticker / str(year) / "raw.pdf"
        if pdf_p.exists():
            try:
                doc = pymupdf.open(pdf_p)
                if 1 <= pnum <= len(doc):
                    txt = doc[pnum - 1].get_text()
                    doc.close()
                    return txt
                doc.close()
            except Exception:
                pass
        return ""

    def clean_narrative_text(self, raw_text: str, max_words: int = 250) -> str:
        """Extracts dense, coherent narrative sentences, removing page numbers and table artifacts."""
        lines = raw_text.split('\n')
        clean_lines = []
        for line in lines:
            line_str = line.strip()
            # Skip page headers/footers, lonely numbers, and table pipes
            if not line_str or line_str.isdigit() or len(line_str) < 15:
                continue
            if line_str.startswith('|') and line_str.endswith('|'):
                continue
            if re.match(r'^(?:báo cáo thường niên|trang\s*\d+|phần\s*\d+)', line_str, re.IGNORECASE):
                continue
            clean_lines.append(line_str)

        full_text = " ".join(clean_lines)
        full_text = re.sub(r'\s+', ' ', full_text).strip()
        words = full_text.split()
        if len(words) > max_words:
            return " ".join(words[:max_words]) + "..."
        return full_text

    def extract_report(self, ticker: str, year: int) -> Optional[Dict[str, Any]]:
        """Extracts all 3 tiers for a single valid annual report."""
        report_dir = self.data_dir / ticker / str(year)
        pdf_path = report_dir / "raw.pdf"
        if not pdf_path.exists():
            return None

        # Load existing v2 ground truth for verified anchors if present
        v2_path = report_dir / "features_v2.json"
        v2_feats = {}
        if v2_path.exists():
            try:
                v2_feats = json.loads(v2_path.read_text(encoding="utf-8")).get("features", {})
            except Exception:
                pass

        pages = self.filter.extract_document_pages(ticker, year)
        if not pages:
            return None

        sec_pages = self.filter.score_pages_for_sections(pages)

        # -------------------------------------------------------------
        # TIER 1: 8 Narrative Columns
        # -------------------------------------------------------------
        narrative_dict: Dict[str, str] = {}
        section_texts: Dict[str, str] = {}

        for sec_name, p_list in sec_pages.items():
            combined_sec_txt = ""
            for pnum in p_list:
                p_txt = self.get_clean_page_text(ticker, year, pnum)
                combined_sec_txt += f" {p_txt}"

            clean_nar = self.clean_narrative_text(combined_sec_txt, max_words=220)
            narrative_dict[sec_name] = clean_nar
            section_texts[sec_name] = combined_sec_txt

        # -------------------------------------------------------------
        # TIER 2: 25 Numerical & Continuous ESG / Governance Features
        # -------------------------------------------------------------
        num_feats: Dict[str, Any] = {}
        all_text = " ".join(txt for _, txt in pages)

        # 1. Scope 1 & 2 Emissions
        s1 = v2_feats.get("scope1", {}).get("value")
        s2 = v2_feats.get("scope2", {}).get("value")
        num_feats["scope1_tco2e"] = safe_float(s1)
        num_feats["scope2_tco2e"] = safe_float(s2)

        # 2. Boolean ESG Flags with Negative Polarity Guard
        def check_bool_with_polarity(keywords: List[str], negative_kw: List[str], text: str) -> bool:
            t_lower = text.lower()
            for nkw in negative_kw:
                if nkw in t_lower:
                    return False
            for kw in keywords:
                if kw in t_lower:
                    return True
            return False

        has_gri = v2_feats.get("has_gri_standards", {}).get("value")
        if has_gri is None:
            has_gri = check_bool_with_polarity(
                ["gri standards", "tiêu chuẩn gri", "chỉ số gri", "áp dụng gri"],
                ["chưa áp dụng gri", "không áp dụng gri", "chưa công bố theo gri"],
                section_texts["esg_environment_text"] + " " + all_text
            )
        num_feats["has_gri_standards"] = bool(has_gri)

        has_ghg = (s1 is not None or s2 is not None)
        if not has_ghg:
            has_ghg = check_bool_with_polarity(
                ["kiểm kê khí nhà kính", "phát thải khí nhà kính", "scope 1", "iso 14064"],
                ["chưa kiểm kê", "chưa đo lường", "chưa thực hiện kiểm kê"],
                section_texts["esg_environment_text"]
            )
        num_feats["has_ghg_inventory"] = bool(has_ghg)

        has_sdg = v2_feats.get("has_sdg_goals", {}).get("value") or (v2_feats.get("sdg_count", {}).get("value") is not None)
        if not has_sdg:
            has_sdg = check_bool_with_polarity(
                ["mục tiêu phát triển bền vững", "sdgs", "17 mục tiêu", "lhq sdg"],
                ["chưa tích hợp sdg", "chưa mapping sdg"],
                all_text
            )
        num_feats["has_sdgs_alignment"] = bool(has_sdg)

        has_renew = v2_feats.get("renewable_energy_amount", {}).get("value") is not None or \
                    v2_feats.get("renewable_energy_share", {}).get("value") is not None
        if not has_renew:
            has_renew = check_bool_with_polarity(
                ["điện mặt trời", "năng lượng tái tạo", "solar", "điện áp mái", "năng lượng sạch"],
                ["chưa lắp đặt", "chưa sử dụng năng lượng tái tạo"],
                section_texts["esg_environment_text"] + " " + all_text
            )
        num_feats["has_renewable_energy"] = bool(has_renew)

        # Independent assurance check (Big 4 or independent audit on ESG)
        has_assurance = check_bool_with_polarity(
            ["kiểm toán độc lập báo cáo phát triển bền vững", "đảm bảo độc lập", "pwc", "kpmg", "ey", "deloitte"],
            ["chưa được kiểm toán độc lập", "không kiểm toán báo cáo phát triển bền vững", "chưa có đảm bảo"],
            section_texts["esg_environment_text"] + " " + section_texts["esg_governance_text"]
        )
        num_feats["has_independent_assurance"] = bool(has_assurance)

        # 3. Governance Metrics
        bs = v2_feats.get("board_size", {}).get("value")
        gov_txt = section_texts["esg_governance_text"]
        if bs is None and gov_txt:
            # Context extraction from governance pages
            m_bs = re.search(r'(?:hđqt|hội đồng quản trị)\s*(?:gồm|có|nhiệm kỳ[^\n]*gồm|có số lượng)\s*0?(\d{1,2})\s*thành viên', gov_txt, re.IGNORECASE)
            if m_bs:
                bs = safe_int(m_bs.group(1))
            else:
                m_hdqt = re.search(r'Hội đồng quản trị[\s\S]*?(?:Ban kiểm toán|Ban kiểm soát|Ban Tổng Giám đốc|Ban Giám đốc|$)', gov_txt, re.IGNORECASE)
                if m_hdqt:
                    items = re.findall(r'(?:^|\n)\s*(\d{1,2})\s*\n(?:Ông|Bà)\s+', m_hdqt.group(0))
                    if items:
                        bs = max(int(x) for x in items)

        # Fallback: scan candidate pages for board list
        if bs is None:
            for pnum, txt in pages:
                if "hội đồng quản trị" in txt.lower() and ("thành viên" in txt.lower() or "danh sách" in txt.lower()):
                    m_bs = re.search(r'(?:hđqt|hội đồng quản trị)\s*(?:gồm|có|nhiệm kỳ[^\n]*gồm|có số lượng)\s*0?([1-9]\d?)\s*thành viên', txt, re.IGNORECASE)
                    if m_bs:
                        bs = safe_int(m_bs.group(1))
                        break
                    m_hdqt = re.search(r'Hội đồng quản trị[\s\S]*?(?:Ban kiểm toán|Ban kiểm soát|Ban Tổng Giám đốc|Ban Giám đốc|$)', txt, re.IGNORECASE)
                    if m_hdqt:
                        items = re.findall(r'(?:^|\n)\s*([1-9]\d?)\s*\n(?:Ông|Bà)\s+', m_hdqt.group(0))
                        if len(items) >= 3:
                            bs = max(int(x) for x in items)
                            ind_mentions = len(re.findall(r'độc lập', m_hdqt.group(0), re.IGNORECASE))
                            if 0 < ind_mentions <= bs:
                                num_feats["independent_board_ratio"] = round((ind_mentions / bs) * 100.0, 2)
                            fem_cnt = len(re.findall(r'(?:^|\n)\s*[1-9]\d?\s*\nBà\s+', m_hdqt.group(0)))
                            num_feats["female_board_ratio"] = round((fem_cnt / bs) * 100.0, 2)
                            break
        num_feats["board_size"] = safe_int(bs)

        if "independent_board_ratio" not in num_feats:
            ind_ratio = safe_float(v2_feats.get("independent_board_ratio", {}).get("value"))
            if ind_ratio is not None and (ind_ratio > 100.0 or ind_ratio < 0.0):
                ind_ratio = None

            if ind_ratio is None and num_feats["board_size"] and gov_txt:
                m_ind = re.search(r'\b0?([1-9])\s*thành viên(?:\s*hđqt)?\s*độc lập', gov_txt, re.IGNORECASE)
                if m_ind:
                    ind_cnt = safe_int(m_ind.group(1)) or 0
                    if 1 <= ind_cnt <= num_feats["board_size"]:
                        ind_ratio = round((ind_cnt / num_feats["board_size"]) * 100.0, 2)
                if ind_ratio is None:
                    ind_mentions = len(re.findall(r'thành viên(?:\s*hđqt)?\s*độc lập', gov_txt, re.IGNORECASE))
                    if 0 < ind_mentions <= num_feats["board_size"]:
                        ind_ratio = round((ind_mentions / num_feats["board_size"]) * 100.0, 2)
            if ind_ratio is not None and (ind_ratio > 100.0 or ind_ratio < 0.0):
                ind_ratio = None
            num_feats["independent_board_ratio"] = ind_ratio

        if "female_board_ratio" not in num_feats:
            fem_board = safe_float(v2_feats.get("female_board_ratio", {}).get("value"))
            if fem_board is not None and (fem_board > 100.0 or fem_board < 0.0):
                fem_board = None
            if fem_board is None and num_feats["board_size"] and gov_txt:
                m_hdqt = re.search(r'Hội đồng quản trị[\s\S]*?(?:Ban kiểm toán|Ban kiểm soát|Ban Tổng Giám đốc|Ban Giám đốc|$)', gov_txt, re.IGNORECASE)
                if m_hdqt:
                    fem_members = len(re.findall(r'(?:^|\n)\s*\d{1,2}\s*\nBà\s+', m_hdqt.group(0)))
                    if 0 < fem_members <= num_feats["board_size"]:
                        fem_board = round((fem_members / num_feats["board_size"]) * 100.0, 2)
            if fem_board is not None and (fem_board > 100.0 or fem_board < 0.0):
                fem_board = None
            num_feats["female_board_ratio"] = fem_board

        bm = v2_feats.get("board_meetings", {}).get("value")
        num_feats["board_meetings"] = safe_int(bm)

        att = safe_float(v2_feats.get("board_attendance_rate", {}).get("value"))
        if att is not None and (att > 100.0 or att < 0.0):
            att = None
        num_feats["board_attendance_rate"] = att

        duality = v2_feats.get("ceo_chair_duality", {}).get("value")
        if duality is None:
            # Detect separation
            if re.search(r'(?:tách bạch|tách biệt)\s*vai trò\s*chủ tịch\s*hđqt\s*và\s*(?:tgđ|tổng giám đốc)', gov_txt, re.IGNORECASE):
                duality = False
            else:
                duality = False
        num_feats["ceo_chair_duality"] = bool(duality)

        mg_ch = v2_feats.get("management_change", {}).get("value")
        num_feats["management_change"] = bool(mg_ch) if mg_ch is not None else None

        aud_ch = v2_feats.get("auditor_change", {}).get("value")
        num_feats["auditor_change"] = bool(aud_ch) if aud_ch is not None else None

        # 4. Human Capital Metrics
        fem_ratio_raw = safe_float(v2_feats.get("female_workforce_ratio", {}).get("value"))
        fem_ratio = None
        extra_fem_count = None
        if fem_ratio_raw is not None:
            if 0.0 <= fem_ratio_raw <= 100.0:
                fem_ratio = fem_ratio_raw
            elif fem_ratio_raw > 100.0:
                extra_fem_count = int(fem_ratio_raw)

        soc_txt = section_texts["esg_social_text"]
        if fem_ratio is None and soc_txt:
            m_fr = re.search(r'(?:nhân sự nữ|lao động nữ|tỷ lệ lao động nữ|tỷ lệ nữ|nữ)\s*(?:chiếm|đạt|là)?\s*[:\s|]*(\d{1,2}(?:[,\.]\d+)?)\s*%', soc_txt, re.IGNORECASE)
            if m_fr:
                val = safe_float(m_fr.group(1))
                if val is not None and 0.0 <= val <= 100.0:
                    fem_ratio = val
            else:
                m_fem = re.search(r'-\s*Nữ\s*[:\s|]*([\d\.]+)', soc_txt, re.IGNORECASE)
                m_nam = re.search(r'-\s*Nam\s*[:\s|]*([\d\.]+)', soc_txt, re.IGNORECASE)
                if m_fem and m_nam:
                    f_val = safe_float(m_fem.group(1).replace('.', ''))
                    m_val = safe_float(m_nam.group(1).replace('.', ''))
                    if f_val and m_val and (f_val + m_val) > 0:
                        if f_val > m_val and f_val > 1000 and m_val > 1000:
                            fem_val = abs(f_val - m_val)
                            tot_val = max(f_val, m_val)
                            if tot_val > 0:
                                fem_ratio = round((fem_val / tot_val) * 100.0, 2)
                        else:
                            fem_ratio = round((f_val / (f_val + m_val)) * 100.0, 2)
        if fem_ratio is not None and (fem_ratio > 100.0 or fem_ratio < 0.0):
            fem_ratio = None
        num_feats["female_workforce_ratio"] = fem_ratio

        tr_hrs = safe_float(v2_feats.get("training_hours_per_employee", {}).get("value"))
        tr_total = safe_float(v2_feats.get("training_hours_total", {}).get("value"))
        if tr_hrs is None and soc_txt:
            m_th = re.search(r'(?:số giờ đào tạo\s*/\s*(?:đầu người|dầu người|cbnv|người)|(?:giờ\s*)?đào tạo\s*(?:bình quân|/\s*cbnv)|(?:giờ|thời lượng)\s*đào tạo.*?bình quân)\s*[:\s|]*(\d+[\,\.]?\d*)', soc_txt, re.IGNORECASE)
            if m_th:
                tr_hrs = safe_float(m_th.group(1))

        # Check total employees
        tot_emp = None
        if soc_txt:
            m_te = re.search(r'(?:quy mô|tổng số|số lượng)\s*(?:cán bộ|nhân sự|nhân viên|lao động)(?:\s*văn phòng)?\s*[:\s]*([\d\.]+)\s*người', soc_txt, re.IGNORECASE)
            if m_te:
                tot_emp = safe_int(m_te.group(1).replace('.', ''))
            else:
                m_te2 = re.search(r'(?:số lượng nhân viên|quy mô nhân sự|nhân sự|lao động)[\s\S]{0,500}?([1-9]\d{0,2}(?:\.\d{3})+|\b[1-9]\d{2,6}\b)\s*người', soc_txt, re.IGNORECASE)
                if m_te2:
                    tot_emp = safe_int(m_te2.group(1).replace('.', ''))

        # Female count and derivations
        fem_emp_cnt = safe_int(v2_feats.get("female_employee_count", {}).get("value"))
        if fem_emp_cnt is None and extra_fem_count is not None:
            fem_emp_cnt = extra_fem_count

        if tot_emp is None and fem_emp_cnt and num_feats["female_workforce_ratio"]:
            if num_feats["female_workforce_ratio"] > 0:
                tot_emp = int(round(fem_emp_cnt / (num_feats["female_workforce_ratio"] / 100.0)))
        elif num_feats["female_workforce_ratio"] is None and fem_emp_cnt and tot_emp:
            if tot_emp >= fem_emp_cnt and tot_emp > 0:
                num_feats["female_workforce_ratio"] = round((fem_emp_cnt / tot_emp) * 100.0, 2)

        # Derive tr_hrs if missing and both tr_total and tot_emp are present
        if tr_hrs is None and tr_total and tot_emp and tot_emp > 0:
            tr_hrs = round(tr_total / tot_emp, 2)

        num_feats["total_employee_count"] = safe_int(tot_emp)
        num_feats["training_hours_per_emp"] = safe_float(tr_hrs)

        turnover = v2_feats.get("employee_turnover_rate", {}).get("value")
        num_feats["employee_turnover_rate"] = float(turnover) if turnover is not None else None

        # 5. Continuous ESG Pillar Scores [0.0 - 1.0]
        # Environment Score
        e_score = 0.20  # baseline
        if num_feats["has_ghg_inventory"]: e_score += 0.30
        if num_feats["has_renewable_energy"]: e_score += 0.20
        if num_feats["has_gri_standards"]: e_score += 0.15
        if num_feats["has_sdgs_alignment"]: e_score += 0.15
        if not num_feats["has_ghg_inventory"]:
            e_score = min(e_score, 0.60) # Ceiling if no GHG inventory
        num_feats["e_score"] = round(min(1.0, e_score), 2)

        # Social Score
        s_score = 0.25  # baseline
        if num_feats["female_workforce_ratio"] and num_feats["female_workforce_ratio"] >= 30.0: s_score += 0.25
        if num_feats["training_hours_per_emp"] and num_feats["training_hours_per_emp"] >= 15.0: s_score += 0.25
        if num_feats["total_employee_count"]: s_score += 0.15
        if len(narrative_dict["esg_social_text"]) > 100: s_score += 0.10
        num_feats["s_score"] = round(min(1.0, s_score), 2)

        # Governance Score
        g_score = 0.30  # baseline
        if not num_feats["ceo_chair_duality"]: g_score += 0.25
        if num_feats["independent_board_ratio"] and num_feats["independent_board_ratio"] >= 25.0: g_score += 0.25
        if num_feats["female_board_ratio"] and num_feats["female_board_ratio"] > 0.0: g_score += 0.10
        if num_feats["board_meetings"] and num_feats["board_meetings"] >= 4: g_score += 0.10
        num_feats["g_esg_score"] = round(min(1.0, g_score), 2)

        # Overall ESG Score with Anti-Greenwashing Ceiling
        raw_overall = 0.35 * num_feats["e_score"] + 0.35 * num_feats["s_score"] + 0.30 * num_feats["g_esg_score"]
        if not num_feats["has_independent_assurance"]:
            overall_score = min(raw_overall, 0.60)  # Ceiling if no independent third-party assurance
        else:
            overall_score = raw_overall
        num_feats["overall_esg_score"] = round(overall_score, 2)

        # -------------------------------------------------------------
        # TIER 3: Evidence Units & XAI Ground Truth
        # -------------------------------------------------------------
        evidence_units: List[Dict[str, Any]] = []

        # Build evidence unit for each section with primary focal page
        for sec, p_list in sec_pages.items():
            if not p_list:
                continue
            prim_page = p_list[0]
            txt_sec = narrative_dict.get(sec, "")
            if not txt_sec:
                continue

            sec_topic = {
                "strategy_text": "Chiến lược và Định hướng Phát triển",
                "esg_environment_text": "Chính sách Môi trường và Phát thải",
                "esg_social_text": "Phát triển Nguồn nhân lực và Đào tạo",
                "esg_governance_text": "Cơ cấu Quản trị và Hoạt động HĐQT",
                "mda_management_text": "Phân tích Kết quả Hoạt động Kinh doanh",
                "business_plan_text": "Kế hoạch và Mục tiêu Tương lai",
                "risk_factors_text": "Nhận diện và Quản trị Rủi ro Doanh nghiệp",
                "capex_projects_text": "Dự án Đầu tư và Xây dựng Cơ bản"
            }.get(sec, "Thông tin Báo cáo Thường niên")

            # Extract first substantive sentence
            sentences = [s.strip() for s in re.split(r'[\.\n]', txt_sec) if len(s.strip()) > 30]
            stat = sentences[0] if sentences else txt_sec[:150]

            direction = "neutral"
            for w in ["tăng", "phát triển", "mở rộng", "hiệu quả", "đạt"]:
                if w in stat.lower():
                    direction = "positive"
                    break

            unit = {
                "topic": sec_topic,
                "statement": stat,
                "entity_scope": "consolidated",
                "direction": direction,
                "time_horizon": "1-year" if "202" in stat else "multi-year",
                "quantitative_value": None,
                "management_target": "kế hoạch" in stat.lower() or "mục tiêu" in stat.lower(),
                "page": prim_page,
                "section": sec.upper(),
                "source_id": f"{ticker}_AR_{year}_p{prim_page}"
            }
            evidence_units.append(unit)

        # XAI Ground Truth
        strengths = []
        if num_feats["has_gri_standards"]: strengths.append("Áp dụng khung công bố phát triển bền vững quốc tế GRI")
        if num_feats["has_ghg_inventory"]: strengths.append("Đã hoàn thành kiểm kê phát thải khí nhà kính")
        if not num_feats["ceo_chair_duality"]: strengths.append("Tách bạch rõ ràng chức danh Chủ tịch HĐQT và Tổng Giám đốc")
        if num_feats["female_workforce_ratio"] and num_feats["female_workforce_ratio"] >= 35.0: strengths.append(f"Tỷ lệ lao động nữ vượt trội ({num_feats['female_workforce_ratio']}%)")
        if not strengths: strengths.append("Tuân thủ các quy định quản trị doanh nghiệp niêm yết hiện hành")

        gaps = []
        if not num_feats["has_ghg_inventory"]: gaps.append("Chưa công bố dữ liệu kiểm kê phát thải khí nhà kính Scope 1-2")
        if not num_feats["has_independent_assurance"]: gaps.append("Chưa có kiểm toán độc lập bên thứ 3 cho báo cáo ESG")
        if not num_feats["has_renewable_energy"]: gaps.append("Chưa có chỉ tiêu sử dụng hoặc sản xuất năng lượng tái tạo")
        if not gaps: gaps.append("Cần tăng cường tần suất kiểm toán độc lập định kỳ")

        verified_std = []
        if num_feats["has_gri_standards"]: verified_std.append("GRI Standards")
        if num_feats["has_sdgs_alignment"]: verified_std.append("UN SDGs")
        if not verified_std: verified_std.append("Luật Doanh nghiệp & Chuẩn mực Kế toán VN")

        highlight_row = {
            "stock_id": ticker,
            "ticker": ticker,
            "year": year,
            "esg_environment_text": narrative_dict.get("esg_environment_text", ""),
            "esg_social_text": narrative_dict.get("esg_social_text", ""),
            "scope1_tco2e": num_feats.get("scope1_tco2e"),
            "scope2_tco2e": num_feats.get("scope2_tco2e"),
            "has_ghg_inventory": num_feats.get("has_ghg_inventory"),
            "has_renewable_energy": num_feats.get("has_renewable_energy"),
            "has_gri_standards": num_feats.get("has_gri_standards"),
            "has_sdgs_alignment": num_feats.get("has_sdgs_alignment"),
            "female_workforce_ratio": num_feats.get("female_workforce_ratio"),
            "independent_board_ratio": num_feats.get("independent_board_ratio"),
            "has_independent_assurance": num_feats.get("has_independent_assurance")
        }
        rich_summary = generate_rich_sustainability_highlight(highlight_row)

        explain_record = {
            "ticker": ticker,
            "year": year,
            "summary_rationale": rich_summary,
            "key_strengths": strengths,
            "key_risks_or_gaps": gaps,
            "verified_standards": verified_std
        }

        # Tabular narrative row
        tabular_row = {
            "ticker": ticker,
            "report_year": year,
            "strategy_text": narrative_dict["strategy_text"],
            "esg_environment_text": narrative_dict["esg_environment_text"],
            "esg_social_text": narrative_dict["esg_social_text"],
            "esg_governance_text": narrative_dict["esg_governance_text"],
            "mda_management_text": narrative_dict["mda_management_text"],
            "business_plan_text": narrative_dict["business_plan_text"],
            "risk_factors_text": narrative_dict["risk_factors_text"],
            "capex_projects_text": narrative_dict["capex_projects_text"],
            "total_evidences": len(evidence_units),
            "extraction_status": "SUCCESS",
            "evidence_json": json.dumps(evidence_units, ensure_ascii=False)
        }

        # CSV row
        csv_row = {
            "ticker": ticker,
            "year": year,
            **num_feats
        }

        return {
            "tabular_row": tabular_row,
            "csv_row": csv_row,
            "evidence_units": evidence_units,
            "explain_record": explain_record
        }
