import importlib.util
from pathlib import Path
import fitz


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "run_ticker_batch.py"
spec = importlib.util.spec_from_file_location("run_ticker_batch", SCRIPT)
batch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(batch)


def test_period_is_parsed_from_canonical_pdf_name():
    assert batch.parse_period("CII_Q3_2025.pdf") == (2025, "Q3")


def test_period_parser_rejects_unrecognized_pdf_name():
    try:
        batch.parse_period("CII_annual_report.pdf")
    except ValueError as exc:
        assert "period" in str(exc).lower()
    else:
        raise AssertionError("expected an invalid period to fail")


def test_processor_metadata_supports_canonical_filename():
    import process_bctc

    assert process_bctc.infer_metadata_from_path(r"D:\data\CII\CII_raw\CII_Q3_2025.pdf") == ("CII", 2025, "Q3")


def test_anomaly_detector_handles_non_statement_text_without_name_error():
    import process_bctc

    assert process_bctc.detect_extraction_anomaly("A" * 60) == (False, "OK")


def test_missing_quarters_requires_both_nonempty_outputs(tmp_path, monkeypatch):
    monkeypatch.setattr(batch, "BASE_TICKERS", tmp_path)
    raw = tmp_path / "CII" / "CII_raw"
    raw.mkdir(parents=True)
    doc = fitz.open()
    doc.new_page()
    doc.save(raw / "CII_Q1_2025.pdf")
    output = tmp_path / "CII" / "CII_output"
    full_text = output / "full_text" / "cii_q1_2025_full_text.md"
    summary = output / "summary" / "cii_q1_2025_summary.md"
    full_text.parent.mkdir(parents=True)
    full_text.write_text("## TRANG 01 / 01\ncomplete text", encoding="utf-8")

    assert len(batch.get_missing_quarters("CII")) == 1

    summary.parent.mkdir(parents=True)
    summary.write_text("Tổng số quy tắc kiểm định đạt:** **1/1** quy tắc.", encoding="utf-8")
    assert batch.get_missing_quarters("CII") == []


def test_empty_outputs_are_not_considered_done(tmp_path, monkeypatch):
    monkeypatch.setattr(batch, "BASE_TICKERS", tmp_path)
    raw = tmp_path / "CII" / "CII_raw"
    raw.mkdir(parents=True)
    doc = fitz.open()
    doc.new_page()
    doc.save(raw / "CII_Q1_2025.pdf")
    output = tmp_path / "CII" / "CII_output"
    for child in ("full_text", "summary"):
        path = output / child / f"cii_q1_2025_{child}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("", encoding="utf-8")

    assert len(batch.get_missing_quarters("CII")) == 1
