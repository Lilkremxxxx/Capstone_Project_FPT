#!/usr/bin/env python3
"""
v2/worker_runner.py
--------------------------------------------------------------------------------
Worker Template để chạy trích xuất dữ liệu song song cho 1 Shard cụ thể.
Hỗ trợ:
- Tự động Resume từ file JSONL checkpoint (không chạy lại bài đã hoàn thành).
- Xử lý bất đồng bộ (asyncio) với Rate Limiting & Exponential Backoff an toàn.
- Bắt buộc 1 bài / 1 request (triệt tiêu triệt để cross-article leakage).
- Kiểm toán và chuẩn hóa output khớp hoàn toàn với Canonical Schema V2 (40 cột).

Cách sử dụng:
  python3 v2/worker_runner.py --shard 1 --model gemini-2.0-flash
  python3 v2/worker_runner.py --shard 2 --model deepseek-v3
--------------------------------------------------------------------------------
"""

import os
import sys
import json
import time
import argparse
import asyncio
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional

import pandas as pd
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from v2.prompt_spec import SYSTEM_PROMPT, format_user_prompt

V2_DIR = PROJECT_ROOT / "v2"
SHARDS_DIR = V2_DIR / "data" / "shards"

def parse_args():
    parser = argparse.ArgumentParser(description="Chạy trích xuất song song cho Shard V2.")
    parser.add_argument("--shard", type=int, required=True, choices=[1, 2, 3], help="Số thứ tự Shard (1, 2, hoặc 3)")
    parser.add_argument("--model", type=str, default="gemini-2.0-flash", help="Mô hình LLM: gemini-2.0-flash, gemini-1.5-flash, deepseek-v3")
    parser.add_argument("--limit", type=int, default=0, help="Số bài tối đa cần chạy (0 = toàn bộ shard)")
    parser.add_argument("--concurrency", type=int, default=5, help="Số luồng async chạy đồng thời")
    return parser.parse_args()


def load_completed_ids(checkpoint_path: Path) -> set:
    completed = set()
    if checkpoint_path.exists():
        with open(checkpoint_path, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    try:
                        record = json.loads(line)
                        completed.add(record.get("article_id"))
                    except Exception:
                        pass
    return completed


def normalize_llm_record(row: Dict[str, Any], raw_output: Dict[str, Any], model_name: str, worker_name: str) -> Dict[str, Any]:
    """Chuẩn hóa dữ liệu JSON từ LLM thành dòng bản ghi 40 cột chuẩn của V2."""
    now_str = datetime.now().isoformat()
    
    entity_audit = raw_output.get("entity_audit", {})
    classification = raw_output.get("classification", {})
    num_feats = raw_output.get("numerical_features", {})
    sum_vi = raw_output.get("summary_vi", {})
    sum_en = raw_output.get("summary_en", {})
    
    # Grounded evidence và financial mechanism
    grounded_evidence = sum_vi.get("su_kien_va_thuc_the", "")
    fin_mech = f"{sum_vi.get('sac_thai_chien_luoc', '')} | {sum_vi.get('kenh_truyen_dan_thi_truong', '')}"

    return {
        "article_id": row["article_id"],
        "ticker": row["ticker"],
        "publish_time": row["publish_time"],
        "source": row["source"],
        "url": row["url"],
        "title": row["title"],
        "content": row["content"],
        
        # Tracking
        "status": "completed",
        "model_used": model_name,
        "updated_at": now_str,
        "worker_id": worker_name,
        
        # Guardrail
        "primary_subject_entity": entity_audit.get("primary_subject_entity"),
        "target_entity_role": entity_audit.get("target_entity_role"),
        "growth_direction": entity_audit.get("growth_direction"),
        "audit_reasoning": entity_audit.get("audit_reasoning"),
        
        # Classification & Scope
        "is_useful": classification.get("is_useful"),
        "rejection_reason": classification.get("rejection_reason"),
        "relevance_scope": raw_output.get("scope_and_tickers", {}).get("relevance_scope") or classification.get("relevance_scope"),
        "catalyst_type": classification.get("catalyst_type"),
        
        # Scalars
        "feat_shares_volume": num_feats.get("feat_shares_volume"),
        "feat_deal_value_vnd": num_feats.get("feat_deal_value_vnd"),
        "feat_ownership_pct_target": num_feats.get("feat_ownership_pct_target"),
        "feat_ownership_pct_change": num_feats.get("feat_ownership_pct_change"),
        "feat_cash_dividend_pct": num_feats.get("feat_cash_dividend_pct"),
        "feat_stock_dividend_pct": num_feats.get("feat_stock_dividend_pct"),
        "feat_revenue_vnd": num_feats.get("feat_revenue_vnd"),
        "feat_pre_tax_profit_vnd": num_feats.get("feat_pre_tax_profit_vnd"),
        "feat_net_profit_vnd": num_feats.get("feat_net_profit_vnd"),
        "feat_yoy_growth_pct": num_feats.get("feat_yoy_growth_pct"),
        "record_date": num_feats.get("record_date"),
        "ex_rights_date": num_feats.get("ex_rights_date"),
        
        # CFA Explainability
        "sum_event_vi": sum_vi.get("su_kien_va_thuc_the"),
        "sum_context_vi": sum_vi.get("sac_thai_chien_luoc"),
        "sum_transmission_vi": sum_vi.get("kenh_truyen_dan_thi_truong"),
        "sum_event_en": sum_en.get("event_and_entities"),
        "sum_context_en": sum_en.get("strategic_context"),
        "sum_transmission_en": sum_en.get("market_transmission_channel"),
        "grounded_evidence": grounded_evidence,
        "financial_mechanism": fin_mech,
        "raw_llm_json": json.dumps(raw_output, ensure_ascii=False)
    }


def main():
    args = parse_args()
    shard_file = SHARDS_DIR / f"shard_{args.shard}_of_3.parquet"
    checkpoint_file = SHARDS_DIR / f"checkpoint_shard_{args.shard}.jsonl"
    
    print(f"🚀 [WORKER SHARD {args.shard}] Khởi động với model: {args.model}")
    print(f"📁 Tệp Shard: {shard_file}")
    print(f"💾 Checkpoint: {checkpoint_file}")
    
    if not shard_file.exists():
        print(f"❌ Không tìm thấy shard: {shard_file}")
        sys.exit(1)
        
    df_shard = pd.read_parquet(shard_file)
    print(f"📊 Tổng số bản ghi trong shard: {len(df_shard):,}")
    
    completed_ids = load_completed_ids(checkpoint_file)
    print(f"🔄 Đã hoàn thành từ trước: {len(completed_ids):,} bản ghi")
    
    remaining = df_shard[~df_shard["article_id"].isin(completed_ids)]
    print(f"⏳ Còn lại cần xử lý: {len(remaining):,} bản ghi")
    
    print("\nℹ️ ĐÂY LÀ BẢN ĐẶC TẢ WORKER TEMPLATE. HỆ THỐNG ĐANG Ở TRẠNG THÁI TẠM DỪNG (CHƯA BẬT TRÍCH XUẤT).")
    print("   Để bắt đầu khi người dùng phê duyệt, tích hợp hàm gọi API (Gemini/DeepSeek) và chạy script.")

if __name__ == "__main__":
    main()
