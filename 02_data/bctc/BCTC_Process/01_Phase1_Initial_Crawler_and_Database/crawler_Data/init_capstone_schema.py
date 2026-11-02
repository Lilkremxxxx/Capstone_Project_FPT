"""
Initialize PostgreSQL database schema extensions for the AI Capstone Project:
Multi-Task Decoder-Only Transformer for Hybrid Data (Time-Series, Financial-Text, ESG).

Extends existing donganhcapital schema with:
1. Vietnam market specific columns for stock_ohlc and stocks.
2. financial_reports_quarterly: Fundamental quantitative and qualitative MD&A / Notes.
3. esg_metrics_yearly: ESG scores, metrics (CO2, governance) and sustainability report text.
4. capstone_predictions: Multi-task outputs (Trend classification, generated financial rationale, DeBERTa consistency score).
"""

import os
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent / "src"))

from dotenv import load_dotenv
load_dotenv()

from sqlalchemy import text
from data_access.db_connection import get_engine

CAPSTONE_DDL_STATEMENTS = [
    # 1. Alter stock_ohlc to add VN specific price bounds & foreign trading
    """
    ALTER TABLE stock_ohlc 
    ADD COLUMN IF NOT EXISTS ref_price DOUBLE PRECISION,
    ADD COLUMN IF NOT EXISTS ceiling_price DOUBLE PRECISION,
    ADD COLUMN IF NOT EXISTS floor_price DOUBLE PRECISION,
    ADD COLUMN IF NOT EXISTS foreign_buy_vol BIGINT,
    ADD COLUMN IF NOT EXISTS foreign_sell_vol BIGINT,
    ADD COLUMN IF NOT EXISTS matched_value DOUBLE PRECISION;
    """,

    # 2. Alter stocks table to add VN specific market info
    """
    ALTER TABLE stocks
    ADD COLUMN IF NOT EXISTS market_cap DOUBLE PRECISION,
    ADD COLUMN IF NOT EXISTS is_vn30 BOOLEAN DEFAULT FALSE,
    ADD COLUMN IF NOT EXISTS is_vnsi BOOLEAN DEFAULT FALSE,
    ADD COLUMN IF NOT EXISTS first_trading_date DATE;
    """,

    # 3. Quarterly Financial Reports & Text (Modality 2: Financial Text)
    """
    CREATE TABLE IF NOT EXISTS financial_reports_quarterly (
        id BIGSERIAL PRIMARY KEY,
        stock_id VARCHAR(20) NOT NULL REFERENCES stocks(stock_id) ON DELETE CASCADE,
        year INTEGER NOT NULL,
        quarter SMALLINT NOT NULL CHECK (quarter BETWEEN 1 AND 4),
        report_date DATE,
        
        -- Quantitative metrics (BCTC cơ bản)
        revenue DOUBLE PRECISION,
        cogs DOUBLE PRECISION,
        gross_profit DOUBLE PRECISION,
        operating_profit DOUBLE PRECISION,
        net_profit DOUBLE PRECISION,
        total_assets DOUBLE PRECISION,
        total_liabilities DOUBLE PRECISION,
        equity DOUBLE PRECISION,
        cash_and_equivalents DOUBLE PRECISION,
        operating_cash_flow DOUBLE PRECISION,
        eps DOUBLE PRECISION,
        pe DOUBLE PRECISION,
        pb DOUBLE PRECISION,
        roe DOUBLE PRECISION,
        roa DOUBLE PRECISION,
        
        -- Qualitative Text for Transformer Embeddings (Modality 2)
        mda_text TEXT,                          -- Management Discussion & Analysis (Thảo luận ban giám đốc)
        auditor_opinion VARCHAR(100),          -- Ý kiến kiểm toán (Chấp nhận toàn phần, Ngoại trừ, ...)
        financial_notes_summary TEXT,           -- Tóm tắt thuyết minh BCTC
        earnings_call_summary TEXT,             -- Tóm tắt họp ĐHĐCĐ / công bố KQKD
        
        created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
        CONSTRAINT uq_fin_report UNIQUE (stock_id, year, quarter)
    );
    """,
    "CREATE INDEX IF NOT EXISTS idx_fin_report_stock_year ON financial_reports_quarterly (stock_id, year DESC, quarter DESC);",

    # 4. Yearly ESG Metrics & Sustainability Text (Modality 3: ESG Data)
    """
    CREATE TABLE IF NOT EXISTS esg_metrics_yearly (
        id BIGSERIAL PRIMARY KEY,
        stock_id VARCHAR(20) NOT NULL REFERENCES stocks(stock_id) ON DELETE CASCADE,
        year INTEGER NOT NULL,
        
        -- Core ESG pillar scores
        e_score REAL,                           -- Environmental Pillar (Môi trường)
        s_score REAL,                           -- Social Pillar (Xã hội)
        g_score REAL,                           -- Governance Pillar (Quản trị)
        total_esg_score REAL,                   -- Tổng điểm ESG
        
        -- Quantifiable Vietnam-specific ESG metrics
        co2_emissions_scope12 DOUBLE PRECISION, -- Lượng phát thải khí nhà kính Scope 1 & 2 (tấn CO2)
        renewable_energy_pct REAL,              -- Tỷ lệ sử dụng năng lượng tái tạo (%)
        female_workforce_pct REAL,              -- Tỷ lệ lao động nữ (%)
        board_independence_pct REAL,            -- Tỷ lệ thành viên HĐQT độc lập (%)
        is_big4_audited BOOLEAN DEFAULT FALSE,  -- Được kiểm toán bởi Big 4 (PwC, Deloitte, EY, KPMG)
        vnsi_inclusion BOOLEAN DEFAULT FALSE,   -- Thuộc rổ chỉ số VNSI (Top 20 ESG của HOSE)
        csi100_inclusion BOOLEAN DEFAULT FALSE, -- Thuộc Top 100 Doanh nghiệp bền vững CSI (VBCSD)
        
        -- Qualitative Sustainability Narrative for Transformer Embeddings
        sustainability_highlights TEXT,         -- Đoạn tóm tắt báo cáo phát triển bền vững do LLM trích xuất
        report_source_url VARCHAR(500),         -- Đường dẫn file báo cáo gốc
        
        created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
        CONSTRAINT uq_esg_yearly UNIQUE (stock_id, year)
    );
    """,
    "CREATE INDEX IF NOT EXISTS idx_esg_stock_year ON esg_metrics_yearly (stock_id, year DESC);",

    # 5. Capstone Model Multi-Task Predictions & Self-Rationalization Output
    """
    CREATE TABLE IF NOT EXISTS capstone_predictions (
        id BIGSERIAL PRIMARY KEY,
        stock_id VARCHAR(20) NOT NULL REFERENCES stocks(stock_id) ON DELETE CASCADE,
        prediction_date DATE NOT NULL,
        target_horizon_days INTEGER NOT NULL DEFAULT 5,
        target_date DATE NOT NULL,
        model_version VARCHAR(50) NOT NULL,
        
        -- Task 1: Prediction Head (MLP Classification)
        predicted_trend VARCHAR(10) NOT NULL,   -- 'UP', 'DOWN', 'SIDEWAY'
        prob_up REAL NOT NULL,                  -- P(Up)
        prob_down REAL NOT NULL,                -- P(Down)
        confidence_score REAL NOT NULL,         -- Confidence score
        
        -- Task 2: Explanation Head (Causal LM Self-Rationalization)
        explanation_text TEXT NOT NULL,         -- Generated financial rationale text
        prompt_tokens INTEGER,
        completion_tokens INTEGER,
        
        -- Consistency Evaluation (DeBERTa-MNLI NLI Check)
        consistency_score REAL,                 -- Điểm đo lường sự nhất quán (0.0 -> 1.0)
        is_contradictory BOOLEAN DEFAULT FALSE, -- Cờ phát hiện mâu thuẫn giữa prediction và explanation
        
        -- Ground Truth Validation (Evaluated after target_date)
        actual_price_change_pct REAL,           -- % thay đổi giá thực tế sau 5 ngày
        actual_trend VARCHAR(10),               -- Nhãn thực tế ('UP' / 'DOWN')
        is_correct BOOLEAN,                     -- Dự đoán đúng hay sai
        
        -- System & Hardware Benchmark Metrics
        inference_latency_ms REAL,              -- Độ trễ suy luận (ms, target < 200ms)
        peak_vram_mb REAL,                      -- Dung lượng VRAM tiêu thụ (MB, target < 8192 MB)
        
        created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
        CONSTRAINT uq_capstone_pred UNIQUE (stock_id, prediction_date, model_version)
    );
    """,
    "CREATE INDEX IF NOT EXISTS idx_capstone_pred_date ON capstone_predictions (prediction_date DESC);",
    "CREATE INDEX IF NOT EXISTS idx_capstone_pred_stock ON capstone_predictions (stock_id, prediction_date DESC);",
    "CREATE INDEX IF NOT EXISTS idx_capstone_pred_trend ON capstone_predictions (predicted_trend);"
]


def init_capstone_schema():
    print("Connecting to PostgreSQL database...")
    engine = get_engine()
    
    with engine.begin() as conn:
        print("Executing Capstone DDL statements...")
        for stmt in CAPSTONE_DDL_STATEMENTS:
            conn.execute(text(stmt))
        print("Capstone tables and schema alterations completed successfully!")


if __name__ == "__main__":
    init_capstone_schema()
