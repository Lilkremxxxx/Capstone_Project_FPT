import importlib.util
from pathlib import Path
from types import SimpleNamespace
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


def test_audit_candidate_uses_selectable_pdf_text_for_explicit_statement_totals():
    import process_bctc

    markdown = "| B. TÀI SẢN DÀI HẠN | 200 | | 26.189.100.589.945 | 26.123.479.783.438 |"
    native_text = (
        "B. TAI SAN DAI HAN\n200\n26.189.180.589.945\n26.123.479.783.438\n"
        "210\n2.299.519.235.498\n2.294.615.794.308"
    )

    reconciled = process_bctc.reconcile_markdown_with_native_statement_text(markdown, native_text, {"200"})

    assert "| 200 |  | 26.189.180.589.945 | 26.123.479.783.438 |" in reconciled


def test_native_text_reconciliation_ignores_ambiguous_native_rows():
    import process_bctc

    markdown = "| B. TÀI SẢN DÀI HẠN | 200 | | 26.189.100.589.945 | 26.123.479.783.438 |"
    native_text = "200\n26.189.180.589.945"

    reconciled = process_bctc.reconcile_markdown_with_native_statement_text(markdown, native_text, {"200"})

    assert reconciled == markdown


def test_audit_reread_prompt_distinguishes_row_ordinals_from_accounting_codes():
    import process_bctc

    prompt = process_bctc.build_extraction_prompt(
        is_landscape=True,
        verification_pass=True,
        verification_context="Failed rules: IS_001; codes to verify: 01, 02, 10",
    )

    assert "01, 02, 10" in prompt
    assert "số thứ tự dòng" in prompt.lower()
    assert "cột mã số" in prompt.lower()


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


def test_missing_quarters_uses_explicit_data_root(tmp_path, monkeypatch):
    default_root = tmp_path / "default"
    pc_tuan_root = tmp_path / "PC_Tuan"
    monkeypatch.setattr(batch, "BASE_TICKERS", default_root)

    raw = pc_tuan_root / "CII" / "CII_raw"
    raw.mkdir(parents=True)
    doc = fitz.open()
    doc.new_page()
    doc.save(raw / "CII_Q1_2025.pdf")

    output = pc_tuan_root / "CII" / "CII_output"
    full_text = output / "full_text" / "cii_q1_2025_full_text.md"
    summary = output / "summary" / "cii_q1_2025_summary.md"
    full_text.parent.mkdir(parents=True)
    full_text.write_text("## TRANG 01 / 01\ncomplete text", encoding="utf-8")
    summary.parent.mkdir(parents=True)
    summary.write_text("Tổng số quy tắc kiểm định đạt:** **1/1** quy tắc.", encoding="utf-8")

    assert batch.get_missing_quarters("CII", data_root=pc_tuan_root) == []


def test_missing_raw_directory_fails_closed(tmp_path):
    try:
        batch.get_missing_quarters("PDR", data_root=tmp_path / "PC_Tuan")
    except FileNotFoundError as exc:
        assert "PDR" in str(exc)
    else:
        raise AssertionError("a missing ticker raw directory must not look complete")


def test_cli_data_root_selects_machine_folder_for_dry_run(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(batch, "BASE_TICKERS", tmp_path / "default")
    raw = tmp_path / "PC_Tuan" / "CII" / "CII_raw"
    raw.mkdir(parents=True)
    doc = fitz.open()
    doc.new_page()
    doc.save(raw / "CII_Q1_2025.pdf")

    batch.main(["--tickers", "CII", "--data-root", str(tmp_path / "PC_Tuan"), "--dry-run"])

    output = capsys.readouterr().out
    assert f"Output base: {tmp_path / 'PC_Tuan'}" in output
    assert "CII_Q1_2025.pdf" in output


def test_cli_defaults_to_configured_data_root(tmp_path, monkeypatch, capsys):
    data_root = tmp_path / "default"
    (data_root / "CII" / "CII_raw").mkdir(parents=True)
    monkeypatch.setattr(batch, "BASE_TICKERS", data_root)
    batch.main(["--tickers", "CII", "--dry-run"])

    assert f"Output base: {data_root.resolve()}" in capsys.readouterr().out


def test_cli_resolves_relative_data_root_for_dry_run(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(batch, "BASE_TICKERS", Path("relative-default"))
    raw = tmp_path / "relative-data" / "CII" / "CII_raw"
    raw.mkdir(parents=True)
    document = fitz.open()
    document.new_page()
    document.save(raw / "CII_Q1_2025.pdf")

    batch.main(["--tickers", "CII", "--data-root", "relative-data", "--dry-run"])

    output = capsys.readouterr().out
    assert f"Output base: {(tmp_path / 'relative-data').resolve()}" in output
    assert "[DRY] Would process: CII_Q1_2025.pdf" in output


def test_download_helpers_choose_assigned_machine_folder():
    from scripts.data_layout import ticker_directory

    assert ticker_directory("VRE", Path("BCTC_Theo_Ma")) == Path("BCTC_Theo_Ma/PC_Tuan/VRE")
    assert ticker_directory("ACB", Path("BCTC_Theo_Ma")) == Path("BCTC_Theo_Ma/Lap_Nam/ACB")
    assert ticker_directory("DGC", Path("BCTC_Theo_Ma")) == Path("BCTC_Theo_Ma/PC_Bang/DGC")


def test_default_tickers_match_pc_bang_allocation():
    assert batch.ALL_TICKERS == [
        "CII", "DXG", "FPT", "HAG", "HPG", "ITA", "KBC", "MWG",
        "NVL", "SBT", "VHM", "VIC", "VNM", "DGC", "DCM", "DPM",
    ]


def test_run_pdf_writes_to_explicit_data_root(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(
        batch.subprocess,
        "run",
        lambda command, cwd: calls.append(command) or SimpleNamespace(returncode=0),
    )
    data_root = tmp_path / "PC_Tuan"

    assert batch.run_pdf("CII", "CII_Q1_2025.pdf", "http://localhost:11434",
                         "qwen2.5vl:7b", data_root=data_root)

    command = calls[0]
    output_dir = command[command.index("--output-dir") + 1]
    assert Path(output_dir) == data_root / "CII" / "CII_output"


def test_evaluator_uses_explicit_data_root(tmp_path, monkeypatch):
    calls = []
    data_root = tmp_path / "Lap_Nam"
    report = data_root / "ACB" / "ACB_output" / "evaluation" / "ACB_evaluation.json"
    report.parent.mkdir(parents=True)
    report.write_text('{"decision": "PASSED_PRODUCTION_READY"}', encoding="utf-8")
    monkeypatch.setattr(
        batch.subprocess,
        "run",
        lambda command, cwd: calls.append(command) or SimpleNamespace(returncode=0),
    )

    assert batch.evaluate_after_ticker("ACB", data_root=data_root)
    command = calls[0]
    assert command[command.index("--data-root") + 1] == str(data_root)


def test_inc_net_revenue_accepts_negative_deductions_reversal():
    from financial_pipeline.src.pipeline.accounting_math_validator import AccountingMathValidator

    inc = {
        "01": 3559545306709.0,
        "02": -3610561757.0,
        "10": 3563155868466.0,
    }
    results = AccountingMathValidator.validate_income_statement(inc)
    rule = next(r for r in results if r.rule_name == "INC_NET_REVENUE")
    assert rule.passed is True
    assert rule.expected == 3563155868466.0


def test_table_parser_normalizes_diacritics_in_statement_titles():
    from financial_pipeline.src.processing.table_parser import TableValueParser

    text = (
        "## TRANG 02 / 33\n"
        "# BẢNG CÂN ĐỒI KẾ TOÁN HỢP NHẤT\n"
        "| Chỉ tiêu | Mã số | Số cuối kỳ |\n"
        "| --- | --- | --- |\n"
        "| Tài sản ngắn hạn | 100 | 84.954.320.215.485 |\n"
    )
    res = TableValueParser.parse_all_statements(text)
    assert res["bs"].get("100") == 84954320215485.0


def test_table_parser_rejects_sequential_dummy_placeholders():
    from financial_pipeline.src.processing.table_parser import TableValueParser

    assert TableValueParser.parse_number("1,234,567") is None
    assert TableValueParser.parse_number("2,345,678") is None
    assert TableValueParser.parse_number("3,456,789") is None
    assert TableValueParser.parse_number("4,567,890") is None

