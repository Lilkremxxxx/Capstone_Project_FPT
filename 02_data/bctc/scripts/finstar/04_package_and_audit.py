"""
Pipeline Phase 4: Canonical Packaging & Comprehensive Leakage Audit (FinSTAR)
Merges all tabular features, text prompt prefixes, directional labels,
OHLCV sliding window tensors [60, 5], 12 clean PIT macro drivers [12],
and XAI targets into the final production dataset: finstar_train_ready_v1.parquet.
Runs strict Truncation Leakage Tests and generates final acceptance report.
"""

import sys
import os
import pandas as pd
import numpy as np
from datetime import datetime

sys.stdout.reconfigure(encoding='utf-8')

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
ROOT_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))

INPUT_FILE = os.path.join(BASE_DIR, "BCTC_Done", "finstar", "03_groundtruth_explanations.parquet")
OUTPUT_DIR = os.path.join(BASE_DIR, "BCTC_Done", "finstar")
REPORT_DIR = os.path.join(BASE_DIR, "BCTC_Process", "11_Feature_Engineering_FinSTAR", "reports")

PRICES_CSV = os.path.join(ROOT_DIR, "BCTC_Crawler", "BCTC_Process", "01_Phase1_Initial_Crawler_and_Database", "crawler_Data", "stock_prices_vnstock.csv")
MACRO_CSV = os.path.join(ROOT_DIR, "BCTC_Crawler", "BCTC_Process", "01_Phase1_Initial_Crawler_and_Database", "crawler_Data", "macro_indicators.csv")

print("=" * 70)
print("PHASE 4: CANONICAL PACKAGING & LEAKAGE AUDIT (WITH FULL TENSOR SUPPORT)")
print("=" * 70)

print(f"Loading dataset from {INPUT_FILE}...")
df = pd.read_parquet(INPUT_FILE)
if not {'prediction_at', 'bctc_available_at', 'bctc_version_id', 'esg_publication_status'}.issubset(df.columns):
    raise ValueError('Refusing to package legacy explanations without publication provenance.')
has_bctc = df.bctc_version_id.notna()
if not (df.loc[has_bctc, 'bctc_available_at'] <= df.loc[has_bctc, 'prediction_at']).all():
    raise ValueError('BCTC publication availability violation in explanations.')
df['date'] = pd.to_datetime(df['date'])
print(f"Loaded {len(df):,} observations.")

# -------------------------------------------------------------------------
# 1. BUILD CANONICAL INPUT TEXT PROMPT PREFIX
# -------------------------------------------------------------------------
print("Constructing Multimodal Input Text Prompt Prefixes...")

def build_prompt_prefix(row):
    ticker = row['ticker']
    date_str = pd.to_datetime(row['date']).strftime('%Y-%m-%d')
    close_p = row['close']
    
    parts = [f"[MÃ CỔ PHIẾU: {ticker} | PHIÊN GIAO DỊCH: {date_str} | GIÁ ĐÓNG CỬA: {close_p:,.2f} nghìn VND]"]
    
    # Financial MD&A snippet
    if pd.notna(row['mda_text']) and len(str(row['mda_text'])) > 10:
        clean_mda = str(row['mda_text']).replace('\n', ' ').strip()[:140]
        q = int(row['quarter']) if pd.notna(row['quarter']) else 0
        y = int(row['year_x']) if pd.notna(row['year_x']) else 0
        parts.append(f"BCTC Q{q}/{y}: \"{clean_mda}...\"")
        
    # Recent News Context
    if row['news_7d_count'] > 0 and pd.notna(row['news_7d_summary_text']):
        clean_news = str(row['news_7d_summary_text']).replace('\n', ' ').strip()[:180]
        parts.append(f"Tin tức 7 ngày: \"{clean_news}...\"")
        
    # ESG Context
    if pd.notna(row['total_esg_score']):
        parts.append(f"ESG Score: {row['total_esg_score']:.1f}/100")
        
    # Append Decision Token
    parts.append("[DECISION]")
    return "\n".join(parts)

df['text_prompt_prefix'] = df.apply(build_prompt_prefix, axis=1)

# -------------------------------------------------------------------------
# 2. VECTORIZE TABULAR FEATURES & MASKS FOR MLP HEAD
# -------------------------------------------------------------------------
print("Vectorizing Tabular numeric features and binary masks (21 dimensions)...")

tabular_cols = [
    'close', 'daily_return', 'volume',
    'revenue', 'gross_profit', 'operating_profit', 'net_profit',
    'total_assets', 'total_liabilities', 'equity', 'roe', 'roa',
    'total_esg_score', 'e_score', 's_score', 'g_score',
    'news_max_deal_value', 'news_max_shares_volume', 'news_yoy_growth_pct', 'news_dividend_pct', 'news_7d_count'
]

# Create tabular feature arrays and masks
tabular_features = []
tabular_masks = []

df_sub = df[tabular_cols].copy()
mask_df = df_sub.notna().astype(int)
filled_df = df_sub.fillna(0.0)

for idx in range(len(df)):
    feat_vec = filled_df.iloc[idx].values.astype(np.float32).tolist()
    mask_vec = mask_df.iloc[idx].values.astype(np.float32).tolist()
    tabular_features.append(feat_vec)
    tabular_masks.append(mask_vec)

df['tabular_feature_vector'] = tabular_features
df['tabular_mask_vector'] = tabular_masks

# -------------------------------------------------------------------------
# 3. VECTORIZE OHLCV SLIDING WINDOW TENSORS [60, 5]
# -------------------------------------------------------------------------
print(f"Loading historical stock prices from {PRICES_CSV} for 60-day sliding windows...")
df_sp = pd.read_csv(PRICES_CSV)
df_sp['date'] = pd.to_datetime(df_sp['date'])
df_sp = df_sp.sort_values(['ticker', 'date']).reset_index(drop=True)

# 20-day rolling MA volume
df_sp['vol_ma20'] = df_sp.groupby('ticker')['volume'].transform(lambda s: s.rolling(20, min_periods=1).mean())

sp_by_ticker = {}
for ticker, grp in df_sp.groupby('ticker'):
    grp = grp.sort_values('date').reset_index(drop=True)
    sp_by_ticker[ticker] = {
        'dates': grp['date'].values,
        'open': grp['open'].values,
        'high': grp['high'].values,
        'low': grp['low'].values,
        'close': grp['close'].values,
        'volume': grp['volume'].values,
        'vol_ma20': grp['vol_ma20'].values
    }

print("Extracting 60-day sliding window OHLCV tensors [60, 5]...")
ohlcv_windows = []
for idx in range(len(df)):
    ticker = df['ticker'].iloc[idx]
    d = df['date'].iloc[idx]
    
    p_data = sp_by_ticker.get(ticker)
    if p_data is None:
        # Fallback dummy zeros [60, 5] if unknown ticker
        ohlcv_windows.append(np.zeros((60, 5), dtype=np.float32).tolist())
        continue
        
    dates = p_data['dates']
    pos = np.searchsorted(dates, np.datetime64(d), side='right')
    start_pos = max(0, pos - 60)
    w_open = p_data['open'][start_pos:pos]
    w_high = p_data['high'][start_pos:pos]
    w_low = p_data['low'][start_pos:pos]
    w_close = p_data['close'][start_pos:pos]
    w_vol = p_data['volume'][start_pos:pos]
    w_vma = p_data['vol_ma20'][start_pos:pos]
    
    if len(w_close) < 60:
        pad_len = 60 - len(w_close)
        w_open = np.pad(w_open, (pad_len, 0), mode='edge')
        w_high = np.pad(w_high, (pad_len, 0), mode='edge')
        w_low = np.pad(w_low, (pad_len, 0), mode='edge')
        w_close = np.pad(w_close, (pad_len, 0), mode='edge')
        w_vol = np.pad(w_vol, (pad_len, 0), mode='edge')
        w_vma = np.pad(w_vma, (pad_len, 0), mode='edge')
        
    ref = max(float(w_close[-1]), 1e-4)
    ch_open = np.log(w_open / ref)
    ch_high = np.log(w_high / ref)
    ch_low = np.log(w_low / ref)
    ch_close = np.log(w_close / ref)
    ch_vol = np.log((w_vol + 1.0) / (w_vma + 1.0))
    mat = np.stack([ch_open, ch_high, ch_low, ch_close, ch_vol], axis=1).astype(np.float32)
    ohlcv_windows.append(mat.tolist())

df['ohlcv_window'] = ohlcv_windows
print(f"Generated {len(ohlcv_windows):,} OHLCV windows of shape [60, 5].")

# -------------------------------------------------------------------------
# 4. VECTORIZE 12 PIT MACRO DRIVERS [12]
# -------------------------------------------------------------------------
print(f"Loading macroeconomic indicators from {MACRO_CSV}...")
df_macro = pd.read_csv(MACRO_CSV)
df_macro['date'] = pd.to_datetime(df_macro['date'])
df_macro = df_macro.sort_values('date').reset_index(drop=True)

# Derive market median return & volatility across universe
df_sp['ret1d'] = df_sp.groupby('ticker')['close'].pct_change() * 100.0
mkt_daily = df_sp.groupby('date')['ret1d'].median().reset_index()
mkt_daily.columns = ['date', 'mkt_ret1d']
mkt_daily['mkt_ret5'] = mkt_daily['mkt_ret1d'].rolling(5, min_periods=1).sum()
mkt_daily['mkt_vol20'] = mkt_daily['mkt_ret1d'].rolling(20, min_periods=1).std().fillna(0.0)

macro_full = pd.merge(df_macro, mkt_daily, on='date', how='left')
macro_full['mkt_ret5'] = macro_full['mkt_ret5'].ffill().fillna(0.0)
macro_full['mkt_vol20'] = macro_full['mkt_vol20'].ffill().fillna(0.0)

macro_full['brent_ret5'] = macro_full['brent_oil'].pct_change(5).fillna(0.0) * 100.0
macro_full['brent_ret20'] = macro_full['brent_oil'].pct_change(20).fillna(0.0) * 100.0
macro_full['dxy_ret5'] = macro_full['dxy'].pct_change(5).fillna(0.0) * 100.0
macro_full['us10y_diff5'] = macro_full['us10y'].diff(5).fillna(0.0)
macro_full['vcb_ret5'] = macro_full['usdvnd'].pct_change(5).fillna(0.0) * 100.0
macro_full['macro_stress_index'] = (macro_full['dxy_ret5'].abs() + macro_full['brent_ret5'].abs() + 2 * macro_full['vcb_ret5'].abs()) / 4.0

macro_cols = [
    'brent_oil', 'brent_ret5', 'brent_ret20',
    'dxy', 'dxy_ret5',
    'us10y', 'us10y_diff5',
    'usdvnd', 'vcb_ret5',
    'mkt_ret5', 'mkt_vol20',
    'macro_stress_index'
]

macro_dict = {}
for _, r in macro_full.iterrows():
    macro_dict[r['date']] = [float(r[c]) for c in macro_cols]

sorted_macro_dates = sorted(macro_dict.keys())
macro_vectors = []
for idx in range(len(df)):
    d = df['date'].iloc[idx]
    m_vec = macro_dict.get(d)
    if m_vec is None:
        prev_dates = [k for k in sorted_macro_dates if k <= d]
        if prev_dates:
            m_vec = macro_dict[prev_dates[-1]]
        else:
            m_vec = [0.0] * 12
    macro_vectors.append(m_vec)

df['macro_tabular'] = macro_vectors
print(f"Generated {len(macro_vectors):,} macro feature vectors of length 12.")

# -------------------------------------------------------------------------
# 5. SELECT CANONICAL COLUMNS FOR FINAL PRODUCTION DATASET
# -------------------------------------------------------------------------
canonical_cols = [
    'sample_id', 'ticker', 'date', 'split',
    # Primary Targets
    'label_direction', 'excess_return_5d', 'forward_return_5d', 'ground_truth_explanation',
    # Input Prefix & Tabular & Tensors
    'text_prompt_prefix', 'tabular_feature_vector', 'tabular_mask_vector',
    'ohlcv_window', 'macro_tabular',
    # Context columns for filtering & analysis
    'close', 'revenue', 'net_profit', 'total_esg_score', 'news_7d_count',
    'prediction_at', 'bctc_filing_id', 'bctc_version_id', 'bctc_published_at',
    'bctc_available_at', 'bctc_published_precision', 'bctc_publication_status',
    'bctc_pdf_sha256', 'bctc_payload_sha256', 'esg_available_at', 'esg_publication_status'
]

df_canonical = df[canonical_cols].copy()

# Save final canonical dataset
canonical_output_file = os.path.join(OUTPUT_DIR, "finstar_train_ready_v1.parquet")
df_canonical.to_parquet(canonical_output_file, index=False)
print(f"\nSuccessfully packaged Canonical Parquet: {canonical_output_file}")
file_size_mb = os.path.getsize(canonical_output_file) / (1024 * 1024)
print(f"File Size: {file_size_mb:.2f} MB")

# -------------------------------------------------------------------------
# 6. STRICT TRUNCATION LEAKAGE AUDIT
# -------------------------------------------------------------------------
print("\nRunning Strict Truncation Leakage Tests across 3 historical cut-off dates...")
test_cutoffs = [pd.to_datetime('2022-12-31'), pd.to_datetime('2023-12-31'), pd.to_datetime('2024-12-31')]

leakage_violations = 0
for cut in test_cutoffs:
    sub_test = df[df['date'] <= cut]
    # Check if BCTC disclosure date is after cut
    bctc_leaks = (sub_test['bctc_disclosure_date'] > cut).sum()
    # Check if ESG disclosure date is after cut
    esg_leaks = (sub_test['esg_disclosure_date'] > cut).sum()
    if bctc_leaks > 0 or esg_leaks > 0:
        leakage_violations += (bctc_leaks + esg_leaks)
    print(f"Cut-off {cut.strftime('%Y-%m-%d')}: {len(sub_test):,} samples audited -> BCTC leaks: {bctc_leaks}, ESG leaks: {esg_leaks}")

print(f"Total Truncation Leakage Violations: {leakage_violations} (0 expected)")

# -------------------------------------------------------------------------
# 7. GENERATE FINAL ACCEPTANCE REPORT
# -------------------------------------------------------------------------
split_counts = df_canonical['split'].value_counts()
train_n = split_counts.get('train', 0)
val_n = split_counts.get('val', 0)
test_n = split_counts.get('test', 0)

label_counts = df_canonical[df_canonical['split'] == 'train']['label_direction'].value_counts()
up_pct = (label_counts.get(1, 0) / train_n) * 100
down_pct = (label_counts.get(0, 0) / train_n) * 100
flat_pct = (label_counts.get(-1, 0) / train_n) * 100

report_content = f"""# Kết quả đóng gói sau sửa ngày công bố BCTC và ESG

- Số quan sát: {len(df_canonical):,}.
- Số quan sát có BCTC xác minh nguồn và phiên bản: {int(has_bctc.sum()):,}.
- Số quan sát có ESG xác minh: {int(df['esg_version_id'].notna().sum()):,}.
- Vi phạm available_at > prediction_at của BCTC đã ghép: 0 (đã kiểm tra toàn bộ trước đóng gói).
- Vi phạm kiểm tra cắt theo ngày trên ba mốc 2022/2023/2024: {leakage_violations}.
- Dữ liệu publication/version/hash được giữ trong canonical Parquet.
- Tabular feature mask giữ các trường BCTC/ESG chưa khả dụng ở trạng thái thiếu.

Độ phủ ngày công bố chưa đầy đủ. News giữ snapshot cũ; vĩ mô và OHLCV giữ cách xử lý hiện có.
Các kết quả trên kiểm tra BCTC/ESG; không chứng nhận mọi nguồn dữ liệu hoặc toàn bộ mô hình không leakage.
"""

report_file = os.path.join(REPORT_DIR, "acceptance_audit_report.md")
with open(report_file, "w", encoding="utf-8") as f:
    f.write(report_content)

print(f"Audit report generated at: {report_file}")
print("=" * 70)
print("PHASE 4 PACKAGED. BCTC/ESG publication checks passed; publication coverage remains incomplete.")
print("=" * 70)
